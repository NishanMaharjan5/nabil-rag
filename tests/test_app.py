"""
End-to-end tests for POST /ask: one answerable question, one unanswerable.

These run the real pipeline — real embeddings, the real gate, the real local
model — so each takes 15-40 seconds and both need Ollama running and the index
built. They are skipped with a reason rather than mocked: a mocked gate would
test nothing, since the gate's judgment is the only part of this system that
has ever been the problem.

Both questions come from the frozen eval set (q11 and q47) and both are
checked against the committed run, so these assert behaviour that was
measured, not behaviour that would be nice:

    q11  "what do i need to bring for a gen n acount"  -> answered
    q47  "can i buy bitcoin through nabil"             -> abstained

q09 "what id do i need to bring to start a new acount" was the answerable
case until Phase 7d. The pipeline now abstains on it, and that abstention is
graded CORRECT in data/hand_grades_v2.json — the retrieved passages do not
say which ID is required, so declining is right. The test was asserting the
old behaviour and had been failing silently since rerank_b became the default,
because nobody re-ran it. q11 replaces it: an answered question whose five
listed documents the same grading round marks correct.

Generation is temperature 0, so the wording is stable, but the tests assert
the contract (answered, sources, latency) rather than any exact sentence.

    pytest -q                 # ~1 minute, needs Ollama
    pytest -q -k answerable
"""

import os
import sys

import pytest
import requests

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import answer as pipeline                                        # noqa: E402
from embed import META_FILE, VECTORS_FILE                        # noqa: E402

ANSWERABLE = "what do i need to bring for a gen n acount"
UNANSWERABLE = "can i buy bitcoin through nabil"


def ollama_is_up():
    try:
        requests.get(f"{pipeline.OLLAMA_URL}/api/tags", timeout=2)
        return True
    except requests.RequestException:
        return False


pytestmark = [
    pytest.mark.skipif(not os.path.exists(VECTORS_FILE)
                       or not os.path.exists(META_FILE),
                       reason=f"{VECTORS_FILE} missing — run python embed.py"),
    pytest.mark.skipif(not pipeline.MODEL.startswith("ollama:")
                       or ollama_is_up() is False,
                       reason=f"end-to-end tests run on the local model: "
                              f"set NABIL_MODEL=ollama:qwen2.5:7b and start "
                              f"Ollama (brew services start ollama); "
                              f"now {pipeline.MODEL}"),
]


@pytest.fixture(scope="module")
def client():
    """One client for the module: the index and the embedder load once."""
    from fastapi.testclient import TestClient

    from app import app

    with TestClient(app) as c:        # the `with` is what runs the lifespan
        yield c


def ask(client, question):
    # No timeout= here: TestClient calls the app in-process, and passing one
    # is deprecated. A 40-second answer is normal and must not be cut off.
    response = client.post("/ask", json={"question": question})
    assert response.status_code == 200, response.text
    return response.json()


def test_answerable_question_is_answered(client):
    body = ask(client, ANSWERABLE)

    assert body["answered"] is True
    assert body["answer"] != pipeline.DECLINE
    assert len(body["answer"]) > 40

    # Every source has to be a real, followable URL on the bank's site --
    # the citation fix in Phase 6d was specifically about the model emitting
    # "[passage 1]" instead of something a customer can click.
    assert body["sources"], "an answered question should carry sources"
    for url in body["sources"]:
        assert url.startswith("https://www.nabilbank.com/"), url
    assert len(set(body["sources"])) == len(body["sources"]), "duplicate source"

    # Citations are passage numbers resolved by the server. A number outside
    # the retrieved range must be reported, never resolved to a URL, so this
    # list being non-empty is a finding rather than a crash.
    assert body["out_of_range"] == [], body["out_of_range"]
    for number, url in body["citations"].items():
        assert 1 <= int(number) <= 5, number
        assert url in body["sources"], (number, url)

    assert body["latency_ms"] > 0
    timings = body["timings_ms"]
    assert timings["generation"] > 0
    # The point of the project, asserted: retrieval is milliseconds and the
    # model calls are seconds. 2s of retrieval would mean something broke.
    assert timings["retrieval"] < 2000
    assert body["latency_ms"] >= timings["gate"] + timings["generation"]


def test_unanswerable_question_is_declined(client):
    body = ask(client, UNANSWERABLE)

    assert body["answered"] is False
    assert body["answer"] == pipeline.DECLINE
    # An abstention claims nothing, so it cites nothing. The pages that were
    # searched are not evidence for a refusal.
    assert body["sources"] == []
    assert body["sources_cited"] is False
    assert body["citations"] == {}
    assert body["out_of_range"] == []
    assert body["timings_ms"]["generation"] == 0, \
        "an abstention must not pay for generation"


def test_empty_question_is_rejected(client):
    assert client.post("/ask", json={"question": "   "}).status_code == 422
    assert client.post("/ask", json={}).status_code == 422
