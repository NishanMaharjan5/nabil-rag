"""
A web front end over the measured pipeline.

    uvicorn app:app --reload        then open http://127.0.0.1:8000

Routes:
    GET  /            the demo page (static/index.html)
    POST /ask         {question} -> {answered, answer, sources, latency_ms}
    POST /ask/stream  the same pipeline as server-sent events, so the page can
                      show the answer as it is written
    GET  /health      model name and index size

This module owns no retrieval, gate or generation logic. It loads the index
once, then calls answer.py's functions — `answer()` for the blocking route,
and `gate()` + `generate_stream()` for the streaming one. If the pipeline
changes, the demo changes with it, which is the only way a demo is worth
showing.

Two notes on honesty, both visible in the response:

- `sources` are the URLs the answer actually cited, not everything retrieved.
  The model cites a passage number and `answer.map_citations` resolves it, so
  `citations` gives the {number: url} pairs and `out_of_range` lists any
  number it invented. When an answer cites nothing at all, `sources_cited` is
  false and the retrieved pages are returned instead, so the page can say
  which it is showing rather than passing retrieval off as citation.
- `timings_ms` splits retrieval from the gate from generation, because the
  headline finding of this project is that retrieval is ~9ms and the model
  calls are ~25 seconds.
"""

import asyncio
import json
import os
import re
import threading
import time
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse, StreamingResponse
from pydantic import BaseModel

import answer as pipeline
from display import clean_snippet
from limits import Limits, Refused
import search as retrieval
from embed import load_model
from search import load_index, search

HERE = os.path.dirname(os.path.abspath(__file__))
PAGE = os.path.join(HERE, "static", "index.html")

# One local model, one 8 GB machine: concurrent generation would swap the
# weights in and out and make every request slower than serving them in turn.
# A queued request waits; one that waits too long is told so instead of hanging.
MODEL_LOCK = threading.Lock()
LOCK_TIMEOUT_SECONDS = 180

STATE = {}

# Questions in the frozen set run to 63 characters; 300 is room for a real
# one with context, and a bound on what a visitor can make the model read.
MAX_QUESTION_CHARS = 300

# Rate limits protect a shared, free hosted quota. A local model has none to
# protect, so they default to on for a hosted provider and off for Ollama;
# RATE_LIMITS=on|off overrides. Sizes and privacy rules are in limits.py.
HOSTED = not pipeline.MODEL.startswith("ollama:")
LIMITS_ON = os.environ.get("RATE_LIMITS", "on" if HOSTED else "off") == "on"
LIMITS = Limits()

# Behind a host's proxy the socket peer is the proxy, and the visitor is in
# X-Forwarded-For. Only the last N entries were added by proxies we trust --
# anything to the left of them the visitor could have written -- so the
# visitor is the Nth from the right. 0 (the default) means no proxy: use the
# socket peer, and ignore the header entirely, since anyone can send it.
TRUSTED_PROXY_HOPS = int(os.environ.get("TRUSTED_PROXY_HOPS", "0") or 0)


@asynccontextmanager
async def lifespan(app):
    """Load the index and the embedder once, at startup.

    The embedder goes on the CPU: a 7B model resident in Ollama occupies the
    GPU on this machine, and loading sentence-transformers onto MPS alongside
    it raises torch.OutOfMemoryError. Retrieval takes ~9ms on the CPU anyway.
    """
    vectors, meta = load_index()
    STATE["vectors"] = vectors
    STATE["meta"] = meta
    STATE["embedder"] = load_model(device=os.environ.get("EMBED_DEVICE", "cpu"))
    # One throwaway encode: the first call after loading costs ~170ms of lazy
    # initialisation and every call after it ~7ms. Paying that at startup
    # keeps the first question the demo is asked from looking 20x slower at
    # retrieval than the rest.
    STATE["embedder"].encode(["warm up"], convert_to_numpy=True,
                             normalize_embeddings=True)
    # Same reasoning for the reranker, which costs more: 3.2s to load and a
    # first-call penalty on top. Lazily loading it would charge the demo's
    # first question for both.
    if retrieval.RETRIEVAL_MODE.startswith("rerank"):
        retrieval.reranker().predict([("warm up", "warm up")])
    yield
    STATE.clear()


app = FastAPI(title="Nabil RAG demo", lifespan=lifespan)


class Question(BaseModel):
    question: str


def clean_question(body):
    """The question, or a 422 with a sentence the page can show as it is."""
    question = body.question.strip()
    if not question:
        raise HTTPException(status_code=422, detail="The question is empty.")
    if len(question) > MAX_QUESTION_CHARS:
        raise HTTPException(
            status_code=422,
            detail=f"Please keep questions under {MAX_QUESTION_CHARS} "
                   f"characters (this one is {len(question)}).")
    return question


def client_ip(request):
    if TRUSTED_PROXY_HOPS > 0:
        forwarded = [p.strip() for p in
                     request.headers.get("x-forwarded-for", "").split(",")
                     if p.strip()]
        if forwarded:
            return forwarded[-min(TRUSTED_PROXY_HOPS, len(forwarded))]
    return request.client.host if request.client else ""


def admit(request):
    """A limits ticket, None when limits are off, or a 429 for the visitor."""
    if not LIMITS_ON:
        return None
    try:
        return LIMITS.admit(client_ip(request))
    except Refused as r:
        raise HTTPException(status_code=429, detail=r.message,
                            headers={"Retry-After": str(r.retry_after)})


def settle(ticket, tokens):
    if ticket is not None:
        LIMITS.settle(ticket, tokens)


# What a public visitor is told when something fails. Exception text can name
# internal hosts, and a hosted provider's own error can include the account's
# organisation id, so neither is shown when hosted. Locally the real text is
# the useful thing -- "Ollama is not running" -- so it is shown there.
PROVIDER_LIMIT_MESSAGE = ("The demo has reached its free allowance with the "
                          "model provider for now. Please try again later.")


def public_error(e):
    if isinstance(e, pipeline.RateLimited):
        LIMITS.block_for(getattr(e, "retry_after", 600))
        return PROVIDER_LIMIT_MESSAGE
    if HOSTED:
        return "Something went wrong answering that. Please try again."
    return f"{type(e).__name__}: {e}"


class Answer(BaseModel):
    answered: bool
    answer: str
    sources: list[str]
    latency_ms: int
    sources_cited: bool
    timings_ms: dict
    citations: dict[int, str] = {}
    out_of_range: list[int] = []


def retrieve(question):
    t0 = time.perf_counter()
    hits = search(question, STATE["vectors"], STATE["meta"],
                  STATE["embedder"], k=pipeline.TOP_K)
    return hits, time.perf_counter() - t0


def retrieved_urls(hits):
    urls = []
    for _, m in hits:
        if m["url"] not in urls:
            urls.append(m["url"])
    return urls


# Page furniture the extractor keeps because it is real text on the page, and
# which only wastes the two lines a card has. Display only: the passage the
# model reads, and everything measured, are untouched.
def source_cards(hits):
    """What the page shows per passage while the gate is still thinking.

    Presentational only — title, path and a snippet of the chunk the model
    was handed. Nothing here feeds retrieval, the gate or generation; it
    exists so a viewer can see which pages were found during the ~12 seconds
    before a single word of the answer can exist.
    """
    cards = []
    for n, (score, m) in enumerate(hits, 1):
        title = m.get("title") or m["url"].rsplit("/", 1)[-1]
        cards.append({
            "n": n,
            "url": m["url"],
            "title": title,
            "path": "/" + m["url"].split("//", 1)[-1].split("/", 1)[-1],
            "snippet": clean_snippet(m["text"], title),
        })
    return cards


def resolve(text, hits):
    """(text, sources, cited, citations, out_of_range) for one answer.

    Citation numbers cannot point outside the retrieved set by construction —
    `map_citations` resolves 1..k and flags anything else — so a fabricated
    URL can no longer reach the page. What it can no longer catch is the model
    citing a URL it was never given, because it is no longer asked for URLs;
    that check moves to the out-of-range flag.
    """
    text, citations, cited, bad = pipeline.map_citations(text or "", hits)
    sources = cited if cited else retrieved_urls(hits)
    return text, sources, bool(cited), citations, bad


def hold_the_model():
    if not MODEL_LOCK.acquire(timeout=LOCK_TIMEOUT_SECONDS):
        raise HTTPException(
            status_code=503,
            detail="The model is still busy with another question.")


def wait_for_model(cancel):
    """Acquire MODEL_LOCK, giving up the moment the client has gone.

    Polls rather than blocking for the whole timeout, so a queued request
    whose browser tab was closed does not later run a full pipeline for
    nobody while everyone behind it waits.
    """
    deadline = time.monotonic() + LOCK_TIMEOUT_SECONDS
    while time.monotonic() < deadline:
        if MODEL_LOCK.acquire(timeout=0.25):
            return True
        if cancel.is_set():
            return False
    return False


@app.get("/health")
def health():
    # `retrieval` is reported because dense and hybrid are both shipped and
    # the choice changes the answers. A server that cannot say which one it is
    # running makes "confirm the mode" a matter of trusting whoever started it.
    return {"ok": bool(STATE), "model": pipeline.MODEL,
            "model_label": pipeline.describe_model(),
            "retrieval": retrieval.RETRIEVAL_MODE,
            "chunks": len(STATE.get("meta", [])),
            # whether a question holds the model right now; the disconnect
            # test watches this fall after a client goes away
            "busy": MODEL_LOCK.locked(),
            # site-wide totals only, never anything per visitor
            "limits": LIMITS.snapshot() if LIMITS_ON else None}


@app.get("/")
def index():
    return FileResponse(PAGE)


@app.post("/ask", response_model=Answer)
def ask(body: Question, request: Request):
    question = clean_question(body)
    ticket = admit(request)

    tokens = None
    hold_the_model()
    try:
        prefetched = retrieve(question)
        result = pipeline.answer(question, STATE["vectors"], STATE["meta"],
                                 STATE["embedder"], prefetched=prefetched)
        tokens = result["total_tokens"]
    except pipeline.RateLimited as e:
        # a hosted model's limit, said plainly -- not a 500
        raise HTTPException(status_code=429, detail=public_error(e))
    finally:
        MODEL_LOCK.release()
        settle(ticket, tokens)

    answered = not result["abstained"]
    text, sources, cited, citations, bad = resolve(result["answer"], prefetched[0])
    return Answer(
        answered=answered,
        answer=text,
        # An abstention has no sources: nothing was claimed, so nothing
        # supports it. The pages that were searched are not evidence.
        sources=sources if answered else [],
        sources_cited=cited if answered else False,
        citations=citations if answered else {},
        out_of_range=bad if answered else [],
        latency_ms=round(result["total_seconds"] * 1000),
        timings_ms={
            "retrieval": round(result["retrieval_seconds"] * 1000),
            "gate": round(result["gate_seconds"] * 1000),
            "generation": round(result["answer_seconds"] * 1000),
        },
    )


def sse(event, payload):
    return f"event: {event}\ndata: {json.dumps(payload)}\n\n"


def run_pipeline(question, cancel, emit, ticket=None):
    """One question, start to finish, on a worker thread.

    This thread owns MODEL_LOCK for exactly one run and releases it in its own
    `finally`. That is the fix. The previous version ran the pipeline inside a
    sync generator that Starlette drove from a threadpool, and released the
    lock in the generator's `finally` -- which only runs when the generator is
    finished or closed. When a browser disconnected while the gate was running,
    the generator was left suspended and never closed, the lock was never
    released, and every later question got a 503 after 180 seconds until the
    server was restarted. Reproduced before fixing: one stream abandoned right
    after the "retrieved" event wedged the server permanently.

    `cancel` is set when the client goes away. Generation checks it on every
    streamed chunk and abandons the request, which closes the connection to
    Ollama so it stops work too. The gate is not interruptible -- it keeps its
    exact measured call -- so a client leaving during the gate is noticed when
    the gate returns, at most GATE_MAX_TOKENS later, and generation never
    starts.
    """
    if not wait_for_model(cancel):
        if not cancel.is_set():
            emit("error", {"message": "The model is still busy "
                                      "with another question."})
        settle(ticket, 0)               # nothing was sent to the model
        emit(None, None)
        return
    tokens = None                       # unknown until the run completes
    try:
        t_start = time.perf_counter()
        hits, retrieval_seconds = retrieve(question)
        if cancel.is_set():
            raise pipeline.Cancelled()
        emit("retrieved", {"ms": round(retrieval_seconds * 1000),
                           "count": len(hits),
                           "urls": retrieved_urls(hits),
                           "cards": source_cards(hits)})

        passages = pipeline.format_passages(hits)
        # the gate keeps its exact measured call and cannot be interrupted;
        # a client that leaves during it is noticed the moment it returns,
        # before any generation starts
        verdict, gate_usage, gate_seconds = pipeline.gate(question, passages)
        gate_tokens = gate_usage.input_tokens + gate_usage.output_tokens
        if cancel.is_set():
            raise pipeline.Cancelled()
        answered = bool(verdict.get("answers_question"))
        emit("gate", {"answered": answered,
                      "ms": round(gate_seconds * 1000),
                      "reason": verdict.get("reason", "")})

        if not answered:
            tokens = gate_tokens
            emit("done", {
                "answered": False, "answer": pipeline.DECLINE,
                "sources": [], "sources_cited": False,
                "citations": {}, "out_of_range": [],
                "latency_ms": round((time.perf_counter() - t_start) * 1000),
                "timings_ms": {"retrieval": round(retrieval_seconds * 1000),
                               "gate": round(gate_seconds * 1000),
                               "generation": 0}})
            return

        text, generation_seconds = "", 0.0
        for event in pipeline.generate_stream(question, passages,
                                              cancel=cancel):
            if "delta" in event:
                text += event["delta"]
                emit("delta", {"text": event["delta"]})
            else:
                generation_seconds = event["done"]["seconds"]
                tokens = gate_tokens + sum(event["done"].get("tokens") or [0])
        text, sources, cited, citations, bad = resolve(text, hits)
        emit("done", {
            "answered": True, "answer": text.strip(),
            "sources": sources, "sources_cited": cited,
            "citations": citations, "out_of_range": bad,
            "latency_ms": round((time.perf_counter() - t_start) * 1000),
            "timings_ms": {"retrieval": round(retrieval_seconds * 1000),
                           "gate": round(gate_seconds * 1000),
                           "generation": round(generation_seconds * 1000)}})
    except pipeline.Cancelled:
        pass                        # nobody is listening any more
    except Exception as e:          # noqa: BLE001
        # The page needs to be told, not left spinning. Locally the exception
        # text says what is wrong (Ollama not running); hosted, the visitor
        # gets a sentence and the details stay off the page.
        emit("error", {"message": public_error(e)})
    finally:
        MODEL_LOCK.release()
        settle(ticket, tokens)
        emit(None, None)


@app.post("/ask/stream")
async def ask_stream(body: Question, request: Request):
    """The same three steps, reported as they happen.

    Retrieval and the gate have to finish before a word can be written -- the
    gate's whole job is to decide whether to write one -- so the page gets a
    step-by-step status first and the answer token by token after that.

    The pipeline runs on its own thread and pushes events onto a queue; this
    coroutine only relays them. When the client disconnects, Starlette cancels
    the coroutine, and its `finally` sets `cancel`, which stops the model call
    on the worker at the next chunk. Because the worker never waits on the
    client, a browser that stops reading without closing cannot hold the model
    either: the run finishes, the lock is released, and the events are dropped.
    """
    question = clean_question(body)
    # limits are checked before the stream opens, so a refusal is an ordinary
    # 429 with a sentence in it rather than an event the page must parse
    ticket = admit(request)

    loop = asyncio.get_running_loop()
    queue = asyncio.Queue()
    cancel = threading.Event()

    def emit(name, payload):
        try:
            loop.call_soon_threadsafe(queue.put_nowait, (name, payload))
        except RuntimeError:
            pass                    # the event loop is shutting down

    async def events():
        loop.run_in_executor(None, run_pipeline, question, cancel, emit,
                             ticket)
        try:
            while True:
                name, payload = await queue.get()
                if name is None:
                    break
                yield sse(name, payload)
        finally:
            # runs on normal completion, and when the client disconnects and
            # Starlette cancels this generator -- either way, stop the worker
            cancel.set()

    return StreamingResponse(events(), media_type="text/event-stream",
                             headers={"Cache-Control": "no-cache",
                                      "X-Accel-Buffering": "no"})
