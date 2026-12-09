"""
A browser that goes away mid-answer must not take the model with it.

The bug this guards against was severe and silent. The streaming endpoint
released MODEL_LOCK in a generator's `finally`, which never ran when a client
disconnected while the gate was working -- so one closed browser tab left the
lock held forever, and every later question got a 503 after 180 seconds until
the server was restarted. It was reproduced before it was fixed: a single
stream abandoned right after its "retrieved" event wedged the server for good.

These tests start a real server in a subprocess, because only a real socket
close produces the disconnect the bug needs; an in-process test client does
not reliably deliver one. They need Ollama and the built index, and skip
without them -- so they take a minute or two, and CI does not run them.

    pytest -q tests/test_disconnect.py
"""

import os
import socket
import subprocess
import sys
import time

import pytest
import requests

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

import answer as pipeline                                        # noqa: E402
from embed import META_FILE, VECTORS_FILE                        # noqa: E402

LONG = "can i buy an iphone on emi"            # ~40s of generation when warm
FOLLOW_UP = "can i buy bitcoin through nabil"   # a refusal, ~5s when warm

# How fast the model must be free again after a client leaves.
# During generation cancellation is checked on every streamed chunk, so the
# real figure is a fraction of a second. During the gate it is not -- the gate
# keeps its exact measured call -- so the model frees when the gate returns,
# which GATE_MAX_TOKENS bounds at a few seconds warm. Both bounds are far below
# what the bug produced: a lock that was never released at all.
RELEASE_WITHIN = {"generation": 5.0, "the gate": 20.0}
# "The usual time" for the follow-up refusal is ~5s warm; this is generous,
# and still far below the 180s a leaked lock produces.
FOLLOW_UP_WITHIN = 30.0


def ollama_is_up():
    try:
        requests.get(f"{pipeline.OLLAMA_URL}/api/tags", timeout=2)
        return True
    except requests.RequestException:
        return False


pytestmark = [
    pytest.mark.skipif(not os.path.exists(os.path.join(ROOT, VECTORS_FILE))
                       or not os.path.exists(os.path.join(ROOT, META_FILE)),
                       reason="index missing -- run python embed.py"),
    pytest.mark.skipif(not ollama_is_up(),
                       reason="Ollama is not running (brew services start ollama)"),
]


def free_port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


@pytest.fixture(scope="module")
def server():
    port = free_port()
    proc = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "app:app",
         "--host", "127.0.0.1", "--port", str(port)],
        cwd=ROOT, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        # these tests are about closing the connection to Ollama, so they pin
        # the local model whatever the default is
        env={**os.environ, "NABIL_MODEL": "ollama:qwen2.5:7b"})
    base = f"http://127.0.0.1:{port}"
    deadline = time.monotonic() + 120          # embedder + reranker load
    while time.monotonic() < deadline:
        try:
            if requests.get(f"{base}/health", timeout=1).ok:
                break
        except requests.RequestException:
            pass
        time.sleep(0.5)
    else:
        proc.kill()
        pytest.fail("the server did not start within 120s")
    # warm the model so "the usual time" means the warm time
    requests.post(f"{base}/ask", json={"question": FOLLOW_UP}, timeout=300)
    yield base
    proc.terminate()
    proc.wait(timeout=10)


def busy(base):
    return requests.get(f"{base}/health", timeout=5).json()["busy"]


def abandon_stream_after(base, event_name):
    """Open a stream for a long answer, read until `event_name`, hang up."""
    r = requests.post(f"{base}/ask/stream", json={"question": LONG},
                      stream=True, timeout=300)
    for line in r.iter_lines():
        if line.startswith(f"event: {event_name}".encode()):
            break
    r.close()                                  # the browser tab closes here
    return time.monotonic()


def assert_recovers(base, left_at, where):
    # the model must be free again promptly ...
    while busy(base):
        waited = time.monotonic() - left_at
        assert waited < RELEASE_WITHIN[where], (
            f"MODEL_LOCK still held {waited:.1f}s after a client left during "
            f"{where} -- the abandoned request is still holding the model")
        time.sleep(0.1)
    # ... and the next question is answered normally, in the usual time
    t0 = time.monotonic()
    response = requests.post(f"{base}/ask", json={"question": FOLLOW_UP},
                             timeout=300)
    took = time.monotonic() - t0
    assert response.status_code == 200, (
        f"follow-up got HTTP {response.status_code} after {took:.0f}s -- "
        f"{response.text[:120]}")
    assert response.json()["answered"] is False      # it is a refusal
    assert took < FOLLOW_UP_WITHIN, f"follow-up took {took:.1f}s"
    return time.monotonic() - left_at


def test_disconnect_while_the_gate_runs(server):
    """The case that wedged the server permanently before the fix."""
    assert_recovers(server, abandon_stream_after(server, "retrieved"),
                    "the gate")


def test_disconnect_while_the_answer_is_being_written(server):
    """Mid-generation: Ollama must stop, not finish ~40s of tokens for nobody."""
    assert_recovers(server, abandon_stream_after(server, "delta"),
                    "generation")


def test_an_uninterrupted_stream_still_completes(server):
    """The fix must not break the ordinary path."""
    r = requests.post(f"{server}/ask/stream", json={"question": FOLLOW_UP},
                      stream=True, timeout=300)
    events = [line.split(b": ", 1)[1].decode() for line in r.iter_lines()
              if line.startswith(b"event: ")]
    assert events == ["retrieved", "gate", "done"], events
    assert not busy(server)
