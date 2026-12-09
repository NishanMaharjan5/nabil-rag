"""
Answer a question from Nabil's website, or decline to.

Usage:
    python answer.py "how do i set up viber banking"
    python answer.py --eval          # run the frozen eval set, report gate behaviour

Pipeline:
    retrieve top 5 chunks  ->  abstention gate  ->  answer, or decline

The gate exists because Phase 6b proved a similarity threshold cannot do this
job: the best-match scores for answerable and unanswerable questions overlap
completely (unanswerable median 0.5213 sat ABOVE answerable median 0.5123).
So a model reads the retrieved passages and judges whether they contain the
answer, and that verdict comes back as a schema-constrained JSON object rather
than free text we parse hopefully.
"""

import argparse
import json
import os
import re
import statistics
import sys
import time

# --- The one config value ----------------------------------------------------
# "<provider>:<model>". The default is the hosted model the demo is deployed
# with, chosen in Phase 8 and confirmed by the round-3 hand grades. Any other
# is one environment variable away -- NABIL_MODEL=ollama:qwen2.5:7b runs the
# whole pipeline on a laptop again -- or `--model` for a single CLI run.
#   groq:openai/gpt-oss-120b      a hosted model on Groq's free tier
#                                 (needs GROQ_API_KEY: the gitignored .env
#                                 locally, a host secret when deployed)
#   ollama:qwen2.5:7b             a local model, no API key, no per-token cost
#   anthropic:claude-opus-5-5     the Anthropic API (needs a credential)
#   anthropic:claude-haiku-5-5    cheapest Anthropic model, for cost comparison
DEFAULT_MODEL = "groq:openai/gpt-oss-120b"     # never reassigned
MODEL = os.environ.get("NABIL_MODEL", "").strip() or DEFAULT_MODEL

# data/answer_results.json is the local qwen2.5:7b run that judge.py,
# numeric_check.py and the README's local-model figures read. It stays that
# model's file after the default moved: every run writes its own
# answer_results_<model>.json, and only this model also writes the old name.
REFERENCE_RUN_MODEL = "ollama:qwen2.5:7b"


def describe_model(model=None):
    """A human label for the page: which model, and where it runs."""
    provider, _, name = (model or MODEL).partition(":")
    short = name.rpartition("/")[2]
    where = {"groq": "hosted on Groq", "ollama": "running locally",
             "anthropic": "hosted by Anthropic"}.get(provider, provider)
    return f"{short}, {where}"

TOP_K = 5
MAX_TOKENS = 1024

# The gate returns {"answers_question": bool, "reason": "one sentence"}. Across
# 200 gate calls in four saved runs its output ran to at most 110 tokens, with
# a 95th percentile of 82, so 192 is roughly twice the worst case ever seen.
# This is a bound on a runaway, not a speed trick: generation stops at the stop
# token either way, and the cap only bites if the model fails to emit one --
# in which case a truncated object fails to parse and the gate abstains, which
# is the safe direction.
GATE_MAX_TOKENS = 192

# Hosted models need a larger bound, measured before setting it. On Groq,
# qwen3.8-27b returned "HTTP 400: Failed to generate JSON" for a real gate
# prompt at 192 and valid JSON at 1024, and the gpt-oss models spend output
# tokens on hidden reasoning -- 103-136 of them on one easy gate call -- that
# count against the cap. A cap that cuts the JSON off becomes a parse failure,
# which the gate treats as an abstention, which would inflate exactly the
# false-abstention rate being compared. The local path keeps 192 unchanged.
GATE_MAX_TOKENS_HOSTED = 1024

# Ollama unloads a model after 5 minutes idle by default, and reloading
# qwen2.5:7b costs about 5 seconds on the next question. Holding it for 30
# minutes spans a demo without changing a single token of output.
OLLAMA_KEEP_ALIVE = os.environ.get("OLLAMA_KEEP_ALIVE", "30m")

OLLAMA_URL = os.environ.get("OLLAMA_URL", "http://localhost:11434")


KEY_NAMES = ("ANTHROPIC_API_KEY", "GROQ_API_KEY")


def load_local_key():
    """Read API keys from a gitignored .env if they aren't in the environment.

    Needed because an `export` in one terminal doesn't reach another process.
    .env is in .gitignore so a key cannot be committed by accident, and no
    code path in this project prints, logs or echoes a key's value -- an
    error mentions which variable is missing, never what it contains.
    """
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env")
    if not os.path.exists(path):
        return
    for line in open(path, encoding="utf-8"):
        line = line.strip()
        if line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        key = key.strip()
        if key in KEY_NAMES and not os.environ.get(key):
            os.environ[key] = value.strip().strip("\"'")


load_local_key()

# USD per million tokens, for the cost column. Local models cost nothing per
# token, which is not the same as being free — see the README.
PRICING = {
    "claude-opus-5-5": (4.00, 20.00),
    "claude-haiku-5-5": (0.10, 0.50),
    "claude-sonnet-5-5": (2.00, 10.00),
}

DECLINE = "I don't have information on that on Nabil's website."

GATE_SCHEMA = {
    "type": "object",
    "properties": {
        "answers_question": {
            "type": "boolean",
            "description": "True only if the passages contain the information "
                           "needed to answer the question.",
        },
        "reason": {
            "type": "string",
            "description": "One short sentence explaining the verdict.",
        },
    },
    "required": ["answers_question", "reason"],
    "additionalProperties": False,
}

GATE_SYSTEM = """You judge whether retrieved passages from a bank's website \
contain the answer to a customer's question.

Judge the passages AS A SET, not one at a time. Answer true if any single \
passage, or several of them read together, contain enough to answer the \
question. Answer false only if none of them do.

Retrieval returns the closest matches it can find, so some of the passages \
will be about other products or topics. That is expected and is not a reason \
to refuse. One passage containing the answer is enough, however irrelevant \
the others are.

Answer false when no passage in the set states the answer — the set mentions \
the subject but not the specific fact asked for, or answering would need \
information none of the passages contain. Judge the passages in front of you, \
not what a bank's website probably says.

Being wrong in the direction of false costs the customer one unanswered \
question. Being wrong in the direction of true produces a confident answer to \
a question the bank never answered, which is worse."""

ANSWER_SYSTEM = """You answer customer questions about Nabil Bank using ONLY \
the passages provided.

Rules:
- Use only what the passages say. You have no other knowledge of Nabil Bank, \
of Nepali banking, or of banking in general. Do not supply figures, fees, \
eligibility rules or procedures from outside the passages, even if you are \
confident they are correct and standard.
- Every factual claim needs a citation: the number of the passage it came \
from, in square brackets, at the end of the sentence. A fact from \
[passage 2] is cited [2]. Two passages together are cited [2][4]. Any \
sentence stating a fee, rate, age, amount, document, step or eligibility rule \
ends with at least one bracketed number.
- Cite only the numbers you were given. If five passages are provided, the \
only valid citations are [1] to [5].
- If the passages only partly answer the question, answer that part and say \
plainly what they do not cover.
- A line beginning "- " is one item of a list on the page, and an indented \
one belongs to the item above it. If the passages give several ALTERNATIVE \
ways to do something — "either of the procedures below", separate routes the \
customer picks between — present them as options, not as one sequence of \
steps. Only call something a sequence if the passage presents it as one.
- If the passages list the requirements, documents, fees or eligibility rules \
the question asks about, give that list. Never summarise a list that is in \
front of you as "varies", "depends on the type" or "contact the bank": if a \
passage names five documents, name the five.
- Answer only what was asked. Do not bring in other products or accounts \
unless the question is ambiguous about which one it means, in which case say \
which one you are answering for.
- Be brief. Two or three sentences is usually right, but a list the question \
asks for is not padding — give it in full.
- Write as if speaking directly to a bank customer who cannot see your \
sources. Give the information itself, and put a citation after each fact.
- Do not open with pleasantries or restate the question."""


# --- Model backends ----------------------------------------------------------
# Two providers, one shape: each takes a system prompt, a user prompt and an
# optional JSON schema, and returns (text, usage, seconds).

class Usage:
    def __init__(self, input_tokens=0, output_tokens=0):
        self.input_tokens = input_tokens
        self.output_tokens = output_tokens

    def cost_usd(self, model):
        prices = PRICING.get(model)
        if not prices:
            return 0.0                      # local model: no per-token price
        in_price, out_price = prices
        return (self.input_tokens * in_price
                + self.output_tokens * out_price) / 1_000_000


def call_anthropic(model, system, prompt, schema=None, effort="medium",
                   max_tokens=None):
    import anthropic                        # imported lazily: optional dep

    client = anthropic.Anthropic()
    output_config = {"effort": effort}
    if schema:
        output_config["format"] = {"type": "json_schema", "schema": schema}

    t0 = time.perf_counter()
    response = client.messages.create(
        model=model,
        max_tokens=max_tokens or MAX_TOKENS,
        system=system,
        output_config=output_config,
        messages=[{"role": "user", "content": prompt}],
    )
    seconds = time.perf_counter() - t0

    # Always check stop_reason before reading content.
    if response.stop_reason == "refusal":
        raise RuntimeError(f"model refused: {response.stop_details}")

    text = next((b.text for b in response.content if b.type == "text"), "")
    usage = Usage(response.usage.input_tokens, response.usage.output_tokens)
    return text, usage, seconds


def call_ollama(model, system, prompt, schema=None, effort=None,
                max_tokens=None):
    import requests

    body = {
        "model": model,
        "stream": False,
        "keep_alive": OLLAMA_KEEP_ALIVE,
        "options": {"temperature": 0, "num_predict": max_tokens or MAX_TOKENS},
        "messages": [{"role": "system", "content": system},
                     {"role": "user", "content": prompt}],
    }
    if schema:
        body["format"] = schema             # Ollama's structured-output field

    t0 = time.perf_counter()
    r = requests.post(f"{OLLAMA_URL}/api/chat", json=body, timeout=300)
    seconds = time.perf_counter() - t0
    r.raise_for_status()
    data = r.json()

    usage = Usage(data.get("prompt_eval_count", 0), data.get("eval_count", 0))
    return data["message"]["content"], usage, seconds


GROQ_URL = os.environ.get("GROQ_URL",
                          "https://api.groq.com/openai/v1/chat/completions")

# A per-minute limit is worth waiting out mid-run; a per-day one is not.
# Groq's retry-after on a 429 says which: seconds for tokens-per-minute, far
# longer once the daily allowance is gone.
GROQ_MAX_WAIT_SECONDS = 70
GROQ_MAX_RETRIES = 6

_groq_budget = {"remaining_tokens": None, "reset_at": 0.0}


class StructuredOutputFailed(RuntimeError):
    """Groq rejected the model's output for not matching the strict schema.

    Locally a schema failure arrives as malformed text and json.loads fails;
    on Groq the server validates and answers HTTP 400 instead. It is the same
    event, so gate() treats it the same way: counted as a parse failure, never
    retried, and the gate abstains. Carries the rejected output for the record.
    """

    def __init__(self, message, failed_generation=""):
        super().__init__(message)
        self.failed_generation = failed_generation


class RateLimited(RuntimeError):
    """Groq refused with 429 and the wait is too long to sit through.

    Carries Groq's own explanation -- which limit, how long until it resets --
    so whoever sees it can act on it. Never carries the key.
    """


def _groq_reset_seconds(value):
    """'7.2s', '1m26.4s', '85ms' -> seconds."""
    total = 0.0
    for amount, unit in re.findall(r"([\d.]+)(ms|h|m|s)", value or ""):
        total += float(amount) * {"ms": 0.001, "s": 1, "m": 60, "h": 3600}[unit]
    return total


def _groq_error_text(response):
    try:
        return response.json().get("error", {}).get("message", "")[:300]
    except ValueError:
        return response.text[:300]


def call_groq(model, system, prompt, schema=None, max_tokens=None):
    """Groq's OpenAI-compatible chat endpoint, temperature 0.

    A schema is sent as strict json_schema, which all three candidate models
    accepted, so the gate's prompt needs no "answer in JSON" line added.

    Pacing: Groq reports the tokens left in the current minute on every
    response, and this waits for the reset rather than firing a request that
    will be refused. A 429 anyway is waited out when its retry-after is short
    (a per-minute limit); when it is long (the daily allowance is spent) this
    raises RateLimited with Groq's own message instead of crashing. The time
    reported is the successful request only -- waiting is not latency.
    """
    import requests

    key = os.environ.get("GROQ_API_KEY")
    if not key:
        raise RuntimeError("GROQ_API_KEY is not set: add it to the gitignored "
                           ".env file, or export it")
    body = {
        "model": model,
        "temperature": 0,
        "max_completion_tokens": max_tokens or MAX_TOKENS,
        "messages": [{"role": "system", "content": system},
                     {"role": "user", "content": prompt}],
    }
    if schema:
        body["response_format"] = {"type": "json_schema",
                                   "json_schema": {"name": "verdict",
                                                   "schema": schema,
                                                   "strict": True}}

    # leave room for a ~1,500-token prompt plus its answer before asking
    left = _groq_budget["remaining_tokens"]
    if left is not None and left < 4000:
        time.sleep(max(0.0, _groq_budget["reset_at"] - time.monotonic()))

    for attempt in range(GROQ_MAX_RETRIES + 1):
        t0 = time.perf_counter()
        response = requests.post(GROQ_URL, json=body, timeout=120,
                                 headers={"Authorization": f"Bearer {key}"})
        seconds = time.perf_counter() - t0
        h = response.headers
        if "x-ratelimit-remaining-tokens" in h:
            _groq_budget["remaining_tokens"] = int(h["x-ratelimit-remaining-tokens"])
            _groq_budget["reset_at"] = (time.monotonic() + _groq_reset_seconds(
                h.get("x-ratelimit-reset-tokens")))
        if response.status_code != 429:
            break
        wait = float(h.get("retry-after") or 0) or 2.0
        if wait > GROQ_MAX_WAIT_SECONDS or attempt == GROQ_MAX_RETRIES:
            limited = RateLimited(
                f"Groq rate limit reached for {model}, and the wait is "
                f"{wait / 60:.0f} min: {_groq_error_text(response)}")
            limited.retry_after = wait      # so a server can stop admitting
            raise limited
        time.sleep(wait)

    if not response.ok:
        try:
            err = response.json().get("error", {})
        except ValueError:
            err = {}
        if schema and response.status_code == 400 and err.get("code") in (
                "json_validate_failed", "json_generate_failed"):
            raise StructuredOutputFailed(
                f"{model} output failed the strict schema: {err.get('message', '')}",
                err.get("failed_generation") or "")
        raise RuntimeError(f"Groq returned HTTP {response.status_code} for "
                           f"{model}: {_groq_error_text(response)}")
    data = response.json()
    text = data["choices"][0]["message"].get("content") or ""
    u = data.get("usage", {})
    return text, Usage(u.get("prompt_tokens", 0),
                       u.get("completion_tokens", 0)), seconds


def call_model(system, prompt, schema=None, effort="medium", max_tokens=None):
    provider, _, name = MODEL.partition(":")
    if provider == "anthropic":
        return call_anthropic(name, system, prompt, schema, effort,
                              max_tokens), name
    if provider == "ollama":
        return call_ollama(name, system, prompt, schema,
                           max_tokens=max_tokens), name
    if provider == "groq":
        return call_groq(name, system, prompt, schema,
                         max_tokens=max_tokens), name
    sys.exit(f"unknown provider {provider!r} in MODEL={MODEL!r}")


# --- Pipeline ----------------------------------------------------------------

def format_passages(hits):
    blocks = []
    for i, (score, m) in enumerate(hits, 1):
        blocks.append(f"[passage {i}] source: {m['url']}\n"
                      f"title: {m['title']}\n{m['text']}")
    return "\n\n".join(blocks)


class Cancelled(Exception):
    """The caller went away and asked for the model call to stop.

    Only generation is cancellable mid-call; it already streamed, so a check
    between chunks cannot change a token. The gate is not cancellable: doing
    that means streaming its request, and the gate is the measured component
    of this pipeline, so it keeps its exact call. A client that leaves during
    the gate waits out at most GATE_MAX_TOKENS of it before the model is
    released.

    Streaming the gate was tried and measured, and was not shown to change its
    output: six alternating blocking and streamed calls on one question gave
    one identical answer. An earlier comparison did show one differing phrase,
    but it traced to call ORDER, not transport -- the blocking call had run
    straight after a different question. Temperature 0 is reproducible for
    back-to-back identical calls; Ollama's cache state from the preceding call
    can still nudge a token. Keeping the exact call is the smaller change, not
    a correction of a measured difference.
    """


def gate(question, passages):
    prompt = (f"Customer question: {question}\n\n"
              f"Retrieved passages:\n\n{passages}\n\n"
              f"Do these passages contain the answer?")
    cap = (GATE_MAX_TOKENS_HOSTED if MODEL.startswith("groq:")
           else GATE_MAX_TOKENS)
    try:
        (text, usage, seconds), name = call_model(
            GATE_SYSTEM, prompt, schema=GATE_SCHEMA, effort="low",
            max_tokens=cap)
    except StructuredOutputFailed as e:
        # same rule as a local parse failure: counted, not retried, abstain
        return ({"answers_question": False, "parse_failed": True,
                 "raw": e.failed_generation[:300],
                 "reason": f"gate output failed the schema ({e})"},
                Usage(), 0.0)
    try:
        verdict = json.loads(text)
    except json.JSONDecodeError as e:
        # Schema-constrained output should make this unreachable. Small local
        # models are less reliable at holding a schema, so this is counted and
        # reported rather than retried: how often it fires is a finding.
        # Abstain on failure — a gate that cannot be read is not one that said yes.
        return ({"answers_question": False, "parse_failed": True,
                 "raw": text[:300],
                 "reason": f"gate output unparseable ({e})"}, usage, seconds)
    if not isinstance(verdict, dict) or "answers_question" not in verdict:
        return ({"answers_question": False, "parse_failed": True,
                 "raw": text[:300],
                 "reason": "gate output parsed but did not match the schema"},
                usage, seconds)
    verdict.setdefault("parse_failed", False)
    verdict.setdefault("reason", "")
    return verdict, usage, seconds


# --- Citations ---------------------------------------------------------------
# The model cites a passage number; the code resolves it to that passage's URL.
# This replaces asking a 7B model to copy 60-character URLs by hand, which it
# did at 95% and never quite stopped mangling: on the 25-item sheet one answer
# cited nothing, and two regressed to "[passage 3]" and "According to passage
# 4" — reaching for the number, because the number is what it is looking at.
#
# A number outside the range is flagged, never resolved. Mapping [6] to
# whatever sits in slot 6, or quietly deleting it, would turn an error the
# reader can see into one they cannot.

# "[source: passage 3]", "[passage 3]", "[Passage 3]", "[source: 3]" -> "[3]"
CITE_VARIANT = re.compile(
    r"\[\s*(?:source\s*:\s*)?(?:passages?\s*)?(\d+(?:\s*(?:,|and|&)\s*\d+)*)\s*\]",
    re.I)
# bare prose: "according to passage 4", "see passages 2 and 3" -> "[4]", "[2][3]"
PROSE_VARIANT = re.compile(
    r"\bpassages?\s+(\d+(?:\s*(?:,|and|&)\s*\d+)*)\b", re.I)
CITE_MARKER = re.compile(r"\[(\d+)\]")


# gpt-oss on Groq cites with full-width lenticular brackets -- 【1】, and in
# its browsing format 【1†L5-L9】 -- not [1]. Unmapped, 8 of its 23 answered
# questions looked uncited: the API reported no sources and the page printed
# the brackets raw. The local model never emits them.
FULLWIDTH_CITE = re.compile(r"【\s*(\d+(?:\s*[,、]\s*\d+)*)(?:†[^】]*)?\s*】")


def normalise_citations(text):
    """Rewrite every citation variant the models produce into [n] form."""
    def brackets(match):
        nums = re.findall(r"\d+", match.group(1))
        return "".join(f"[{n}]" for n in nums)
    text = FULLWIDTH_CITE.sub(brackets, text)
    return PROSE_VARIANT.sub(brackets, CITE_VARIANT.sub(brackets, text))


def map_citations(text, hits):
    """(text, {n: url}, [cited urls in order], [out-of-range numbers]).

    `text` comes back with the variants normalised to [n] and nothing else
    altered — the wording stays the model's own, so what is graded is what it
    wrote.
    """
    text = normalise_citations(text)
    urls = [m["url"] for _, m in hits]
    mapping, ordered, bad = {}, [], []
    for raw in CITE_MARKER.findall(text):
        n = int(raw)
        if 1 <= n <= len(urls):
            mapping[n] = urls[n - 1]
            if urls[n - 1] not in ordered:
                ordered.append(urls[n - 1])
        elif n not in bad:
            bad.append(n)
    return text, mapping, ordered, bad


def answer_prompt(question, passages):
    """The generation prompt. Defined once, used by the blocking path and the
    streaming path, so the web demo cannot drift from what was measured."""
    return (f"Passages:\n\n{passages}\n\n"
            f"Customer question: {question}\n\nAnswer:")


def generate(question, passages):
    (text, usage, seconds), name = call_model(
        ANSWER_SYSTEM, answer_prompt(question, passages), effort="medium")
    return text.strip(), usage, seconds


def generate_stream(question, passages, cancel=None):
    """Yield {"delta": text} as the answer is produced, then {"done": {...}}.

    Only the Ollama backend streams; any other provider falls back to the
    blocking call and emits a single delta, so a caller needs no branch. Same
    system prompt, same user prompt, same temperature 0 as generate() — the
    text is identical, it just arrives in pieces. That matters: the web demo
    must not be a second, subtly different pipeline from the measured one.
    """
    import requests

    provider, _, name = MODEL.partition(":")
    if provider != "ollama":
        text, usage, seconds = generate(question, passages)
        yield {"delta": text}
        yield {"done": {"seconds": seconds,
                        "tokens": [usage.input_tokens, usage.output_tokens]}}
        return

    body = {
        "model": name,
        "stream": True,
        "keep_alive": OLLAMA_KEEP_ALIVE,
        "options": {"temperature": 0, "num_predict": MAX_TOKENS},
        "messages": [{"role": "system", "content": ANSWER_SYSTEM},
                     {"role": "user",
                      "content": answer_prompt(question, passages)}],
    }
    t0 = time.perf_counter()
    usage = Usage()
    with requests.post(f"{OLLAMA_URL}/api/chat", json=body,
                       stream=True, timeout=300) as r:
        r.raise_for_status()
        for line in r.iter_lines():
            # checked on every chunk; raising inside the with-block closes the
            # connection, and Ollama stops generating for a client that left
            if cancel is not None and cancel.is_set():
                raise Cancelled()
            if not line:
                continue
            event = json.loads(line)
            piece = event.get("message", {}).get("content", "")
            if piece:
                yield {"delta": piece}
            if event.get("done"):
                usage = Usage(event.get("prompt_eval_count", 0),
                              event.get("eval_count", 0))
    yield {"done": {"seconds": time.perf_counter() - t0,
                    "tokens": [usage.input_tokens, usage.output_tokens]}}


def answer(question, vectors, meta, model, prefetched=None):
    """Answer one question. `prefetched` supplies (hits, seconds) when
    retrieval was done in an earlier pass — see run_eval for why."""
    if prefetched is not None:
        hits, retrieval_seconds = prefetched
    else:
        from search import search
        t0 = time.perf_counter()
        hits = search(question, vectors, meta, model, k=TOP_K)
        retrieval_seconds = time.perf_counter() - t0
    passages = format_passages(hits)

    verdict, gate_usage, gate_seconds = gate(question, passages)

    result = {
        "question": question,
        "best_score": hits[0][0],
        "retrieved": [{"score": s, "url": m["url"], "chunk_id": m["chunk_id"],
                       "source": m.get("source")} for s, m in hits],
        "gate": verdict,
        "retrieval_seconds": retrieval_seconds,
        "gate_seconds": gate_seconds,
        "gate_tokens": [gate_usage.input_tokens, gate_usage.output_tokens],
        "answer_seconds": 0.0,
        "answer_tokens": [0, 0],
    }

    if not verdict.get("answers_question"):
        result["answer"] = DECLINE
        result["abstained"] = True
    else:
        text, usage, seconds = generate(question, passages)
        result["answer"] = text
        result["abstained"] = False
        result["answer_seconds"] = seconds
        result["answer_tokens"] = [usage.input_tokens, usage.output_tokens]

    name = MODEL.partition(":")[2]
    total = Usage(result["gate_tokens"][0] + result["answer_tokens"][0],
                  result["gate_tokens"][1] + result["answer_tokens"][1])
    result["total_seconds"] = (result["retrieval_seconds"]
                               + result["gate_seconds"]
                               + result["answer_seconds"])
    result["total_tokens"] = total.input_tokens + total.output_tokens
    result["cost_usd"] = total.cost_usd(name)
    return result


# --- Entry points ------------------------------------------------------------

def show(result):
    print(f"\nQ: {result['question']}")
    print(f"   best retrieval score: {result['best_score']:.4f}")
    print(f"   gate: answers_question={result['gate']['answers_question']} "
          f"— {result['gate']['reason']}")
    print(f"\nA: {result['answer']}")
    print(f"\n   [{result['total_seconds']:.2f}s, "
          f"{result['total_tokens']} tokens, ${result['cost_usd']:.5f}]")
    print("   retrieved:")
    for r in result["retrieved"]:
        print(f"     {r['score']:.4f} [{r['source']}] {r['url']}")


def eval_paths():
    slug = MODEL.replace(":", "_").replace("/", "_")
    final = os.path.join("data", f"answer_results_{slug}.json")
    return final, final.replace(".json", ".partial.json")


def run_eval(resume=False):
    from embed import load_model
    from search import load_index

    questions = [json.loads(l) for l in
                 open(os.path.join("data", "eval_set.jsonl"), encoding="utf-8")]
    vectors, meta = load_index()
    print(f"model: {MODEL}\n{len(questions)} questions\n")

    # Two passes, deliberately. A 7B model resident in Ollama fills the GPU on
    # an 8 GB machine, and loading the embedding model alongside it raises
    # torch.OutOfMemoryError. So: embed every question first, release the
    # embedder, then make the language-model calls with the GPU to itself.
    from search import search
    # CPU on purpose: the GPU belongs to the local language model, which may
    # still be resident from a previous call (Ollama keeps it ~5 min).
    model = load_model(device="cpu")
    prefetched = []
    t_retrieval = time.perf_counter()
    for q in questions:
        t0 = time.perf_counter()
        hits = search(q["question"], vectors, meta, model, k=TOP_K)
        prefetched.append((hits, time.perf_counter() - t0))
    print(f"retrieved all {len(questions)} in "
          f"{time.perf_counter() - t_retrieval:.1f}s; releasing the embedder")

    del model
    import gc
    gc.collect()
    try:
        import torch
        if torch.backends.mps.is_available():
            torch.mps.empty_cache()
    except Exception:
        pass

    # Progress is saved after every question, so a hosted model's daily
    # limit can split one run across days without losing or redoing work.
    final_path, partial_path = eval_paths()
    results = []
    if resume and os.path.exists(partial_path):
        results = json.load(open(partial_path, encoding="utf-8"))["results"]
        print(f"resuming: {len(results)} of {len(questions)} already done")
    done = {r["qid"] for r in results}

    for q, pre in zip(questions, prefetched):
        if q["qid"] in done:
            continue
        try:
            r = answer(q["question"], vectors, meta, None, prefetched=pre)
        except RateLimited as e:
            json.dump({"model": MODEL, "results": results},
                      open(partial_path, "w"), indent=1)
            print(f"\nSTOPPED at {q['qid']}, {len(results)} of "
                  f"{len(questions)} done.\n{e}\n\nProgress is saved in "
                  f"{partial_path}. When the limit resets, finish with:\n"
                  f"  python answer.py --eval --model {MODEL} --resume")
            return
        r["qid"] = q["qid"]
        r["category"] = q["category"]
        r["answerable"] = bool(q["expected_url"])
        results.append(r)
        json.dump({"model": MODEL, "results": results},
                  open(partial_path, "w"), indent=1)
        flag = "ABSTAIN" if r["abstained"] else "answer "
        print(f"  {q['qid']} [{flag}] {r['total_seconds']:>5.1f}s "
              f"{r['total_tokens']:>5}tok  {q['question'][:46]}")

    unanswerable = [r for r in results if not r["answerable"]]
    answerable = [r for r in results if r["answerable"]]
    correct_abstentions = [r for r in unanswerable if r["abstained"]]
    false_abstentions = [r for r in answerable if r["abstained"]]
    parse_failures = [r for r in results if r["gate"].get("parse_failed")]

    print("\n" + "=" * 66)
    print("ABSTENTION GATE")
    print("=" * 66)
    print(f"  unanswerable, correctly abstained: "
          f"{len(correct_abstentions)}/{len(unanswerable)}")
    print(f"  answerable, wrongly abstained:     "
          f"{len(false_abstentions)}/{len(answerable)} "
          f"({len(false_abstentions)/len(answerable):.1%} false abstention rate)")
    print(f"  gate JSON unparseable:             "
          f"{len(parse_failures)}/{len(results)}")
    for r in parse_failures:
        print(f"    {r['qid']}: {r['gate']['reason']}")
        print(f"       raw: {r['gate'].get('raw', '')[:120]!r}")
    if false_abstentions:
        print("\n  false abstentions (a usable answer withheld):")
        for r in false_abstentions:
            print(f"    {r['qid']} [{r['category']}] {r['question']}")
            print(f"       gate said: {r['gate']['reason']}")
    if len(correct_abstentions) < len(unanswerable):
        print("\n  answered an unanswerable question:")
        for r in unanswerable:
            if not r["abstained"]:
                print(f"    {r['qid']} {r['question']}")
                print(f"       gate said: {r['gate']['reason']}")
                print(f"       answered:  {r['answer'][:150]}")

    print("\n" + "=" * 66)
    print("LATENCY AND COST PER QUESTION")
    print("=" * 66)
    for label, key in (("total seconds", "total_seconds"),
                       ("gate seconds", "gate_seconds"),
                       ("answer seconds", "answer_seconds"),
                       ("total tokens", "total_tokens"),
                       ("cost usd", "cost_usd")):
        values = [r[key] for r in results]
        fmt = ".5f" if key == "cost_usd" else ".2f"
        print(f"  {label:16} median {statistics.median(values):{fmt}} / "
              f"max {max(values):{fmt}}")
    print(f"  {'total run cost':16} ${sum(r['cost_usd'] for r in results):.4f}")

    # Named after the model so a comparison cannot overwrite its own earlier
    # runs. data/answer_results.json is the reference local run, which other
    # scripts and the README cite, so no other model may replace it -- one
    # did, twice, before this rule.
    outputs = [final_path]
    if MODEL == REFERENCE_RUN_MODEL:
        outputs.append(os.path.join("data", "answer_results.json"))
    for out in outputs:
        json.dump({"model": MODEL, "results": results}, open(out, "w"), indent=1)
        print(f"\nper-question detail written to {out}")
    if os.path.exists(partial_path):
        os.remove(partial_path)


def main():
    global MODEL
    parser = argparse.ArgumentParser()
    parser.add_argument("question", nargs="?")
    parser.add_argument("--eval", action="store_true",
                        help="run the frozen evaluation set")
    parser.add_argument("--model", default=None,
                        help=f"override MODEL for this run (now {MODEL!r}; "
                             f"default {DEFAULT_MODEL!r}, or set NABIL_MODEL)")
    parser.add_argument("--resume", action="store_true",
                        help="with --eval: continue a run a rate limit stopped")
    args = parser.parse_args()

    if args.model:
        MODEL = args.model

    if args.eval:
        run_eval(resume=args.resume)
        return
    if not args.question:
        parser.error("give a question, or --eval")

    from embed import load_model
    from search import load_index
    vectors, meta = load_index()
    show(answer(args.question, vectors, meta, load_model()))


if __name__ == "__main__":
    main()
