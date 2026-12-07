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

import json
import os
import re
import threading
import time
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, StreamingResponse
from pydantic import BaseModel, Field

import answer as pipeline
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
    question: str = Field(min_length=1, max_length=500)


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


def source_cards(hits):
    """What the page shows per passage while the gate is still thinking.

    Presentational only — title, path and a snippet of the chunk the model
    was handed. Nothing here feeds retrieval, the gate or generation; it
    exists so a viewer can see which pages were found during the ~12 seconds
    before a single word of the answer can exist.
    """
    cards = []
    for n, (score, m) in enumerate(hits, 1):
        text = " ".join(m["text"].split())
        cards.append({
            "n": n,
            "url": m["url"],
            "title": m.get("title") or m["url"].rsplit("/", 1)[-1],
            "path": "/" + m["url"].split("//", 1)[-1].split("/", 1)[-1],
            "snippet": text[:180] + ("…" if len(text) > 180 else ""),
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
            detail="The local model is still busy with another question.")


@app.get("/health")
def health():
    # `retrieval` is reported because dense and hybrid are both shipped and
    # the choice changes the answers. A server that cannot say which one it is
    # running makes "confirm the mode" a matter of trusting whoever started it.
    return {"ok": bool(STATE), "model": pipeline.MODEL,
            "retrieval": retrieval.RETRIEVAL_MODE,
            "chunks": len(STATE.get("meta", []))}


@app.get("/")
def index():
    return FileResponse(PAGE)


@app.post("/ask", response_model=Answer)
def ask(body: Question):
    question = body.question.strip()
    if not question:
        raise HTTPException(status_code=422, detail="The question is empty.")

    hold_the_model()
    try:
        prefetched = retrieve(question)
        result = pipeline.answer(question, STATE["vectors"], STATE["meta"],
                                 STATE["embedder"], prefetched=prefetched)
    finally:
        MODEL_LOCK.release()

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


@app.post("/ask/stream")
def ask_stream(body: Question):
    """The same three steps, reported as they happen.

    Retrieval and the gate have to finish before a word can be written — the
    gate's whole job is to decide whether to write one — so the page gets a
    step-by-step status for the first ~12 seconds and the answer token by
    token after that. Only generation streams; nothing else could.
    """
    question = body.question.strip()
    if not question:
        raise HTTPException(status_code=422, detail="The question is empty.")

    def events():
        # Not hold_the_model(): a stream is already open, so a busy model has
        # to be reported as an event, and the release below must not run on a
        # lock that was never taken.
        if not MODEL_LOCK.acquire(timeout=LOCK_TIMEOUT_SECONDS):
            yield sse("error", {"message": "The local model is still busy "
                                           "with another question."})
            return
        try:
            t_start = time.perf_counter()
            hits, retrieval_seconds = retrieve(question)
            # the URLs go out now, in order, so the page can resolve [n] as
            # the answer streams instead of waiting for the done event
            yield sse("retrieved", {"ms": round(retrieval_seconds * 1000),
                                    "count": len(hits),
                                    "urls": retrieved_urls(hits),
                                    "cards": source_cards(hits)})

            passages = pipeline.format_passages(hits)
            verdict, _, gate_seconds = pipeline.gate(question, passages)
            answered = bool(verdict.get("answers_question"))
            yield sse("gate", {"answered": answered,
                               "ms": round(gate_seconds * 1000),
                               "reason": verdict.get("reason", "")})

            if not answered:
                yield sse("done", {
                    "answered": False, "answer": pipeline.DECLINE,
                    "sources": [], "sources_cited": False,
                    "latency_ms": round((time.perf_counter() - t_start) * 1000),
                    "timings_ms": {"retrieval": round(retrieval_seconds * 1000),
                                   "gate": round(gate_seconds * 1000),
                                   "generation": 0}})
                return

            text, generation_seconds = "", 0.0
            for event in pipeline.generate_stream(question, passages):
                if "delta" in event:
                    text += event["delta"]
                    yield sse("delta", {"text": event["delta"]})
                else:
                    generation_seconds = event["done"]["seconds"]
            text, sources, cited, citations, bad = resolve(text, hits)
            yield sse("done", {
                "answered": True, "answer": text.strip(),
                "sources": sources, "sources_cited": cited,
                "citations": citations, "out_of_range": bad,
                "latency_ms": round((time.perf_counter() - t_start) * 1000),
                "timings_ms": {"retrieval": round(retrieval_seconds * 1000),
                               "gate": round(gate_seconds * 1000),
                               "generation": round(generation_seconds * 1000)}})
        except Exception as e:                      # noqa: BLE001
            # The page needs to be told, not left spinning. The message is the
            # exception's class and text, which for the usual failure (Ollama
            # not running) says exactly that.
            yield sse("error", {"message": f"{type(e).__name__}: {e}"})
        finally:
            MODEL_LOCK.release()

    return StreamingResponse(events(), media_type="text/event-stream",
                             headers={"Cache-Control": "no-cache",
                                      "X-Accel-Buffering": "no"})
