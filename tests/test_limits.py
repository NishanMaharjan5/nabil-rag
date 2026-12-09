"""The public demo's limits, on a fake clock. No server, no model, no network."""

import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from limits import Limits, Refused                               # noqa: E402

NOON = 1_796_817_600.0          # 2026-12-09 12:00:00 UTC


class Clock:
    def __init__(self, t=NOON):
        self.t = t

    def __call__(self):
        return self.t


def make(**kw):
    clock = Clock()
    defaults = dict(per_ip_per_minute=4, per_ip_per_day=20,
                    daily_question_cap=300, daily_token_budget=140_000,
                    minute_token_budget=1_000_000)
    defaults.update(kw)
    return Limits(clock=clock, **defaults), clock


def test_per_visitor_minute_limit_then_recovers():
    lim, clock = make()
    for _ in range(4):
        lim.settle(lim.admit("1.2.3.4"), 2_000)
    with pytest.raises(Refused) as r:
        lim.admit("1.2.3.4")
    assert "minute" in r.value.message and r.value.retry_after <= 60
    lim.admit("5.6.7.8")                    # someone else is unaffected
    clock.t += 61
    lim.admit("1.2.3.4")


def test_per_visitor_daily_limit_resets_at_midnight_utc():
    lim, clock = make(per_ip_per_day=3)
    for _ in range(3):
        lim.settle(lim.admit("1.2.3.4"), 2_000)
        clock.t += 61
    with pytest.raises(Refused) as r:
        lim.admit("1.2.3.4")
    assert "tomorrow" in r.value.message
    assert r.value.retry_after == 12 * 3600 - 3 * 61    # until midnight UTC
    clock.t = NOON + 12 * 3600 + 1
    lim.admit("1.2.3.4")


def test_site_daily_token_budget_counts_actual_use():
    lim, clock = make(daily_token_budget=10_000, per_ip_per_day=99)
    # each is reserved at 3,600 and settled at 2,000. Three fit (6,000 used,
    # +3,600 = 9,600); by reservations alone only two would have
    for i in range(3):
        lim.settle(lim.admit(f"10.0.0.{i}"), 2_000)
        clock.t += 61
    lim.settle(lim.admit("10.0.0.3"), 2_000)    # 6,000 + 3,600 fits
    # now 8,000 used, and 8,000 + 3,600 > 10,000
    clock.t += 61
    with pytest.raises(Refused) as r:
        lim.admit("10.0.0.4")
    assert "today's free allowance" in r.value.message
    assert "Nepal time" in r.value.message


def test_site_daily_question_cap():
    lim, clock = make(daily_question_cap=2)
    lim.settle(lim.admit("a"), 100)
    lim.settle(lim.admit("b"), 100)
    with pytest.raises(Refused):
        lim.admit("c")


def test_site_minute_budget_admits_two_at_once_not_three():
    lim, clock = make(minute_token_budget=7_500)
    first = lim.admit("a")
    second = lim.admit("b")         # two reservations: 7,200 <= 7,500
    with pytest.raises(Refused) as r:
        lim.admit("c")              # a third would be 10,800
    assert "busy" in r.value.message
    # settling frees room within the same minute: two refusals at 1,500
    # each leave 3,000 used, and 3,000 + 3,600 fits
    lim.settle(first, 1_500)
    lim.settle(second, 1_500)
    lim.admit("c")
    with pytest.raises(Refused):
        lim.admit("d")              # 6,600 + 3,600 does not
    clock.t += 61                   # the minute passes
    lim.admit("d")
def test_unknown_usage_keeps_the_reservation():
    lim, _ = make()
    t = lim.admit("a")
    lim.settle(t, None)
    assert lim.snapshot()["tokens_today"] == Limits.RESERVE_TOKENS


def test_provider_refusal_blocks_everyone_for_a_while():
    lim, clock = make()
    lim.block_for(600)
    with pytest.raises(Refused) as r:
        lim.admit("a")
    assert "model provider" in r.value.message
    clock.t += 601
    lim.admit("a")


def test_no_ip_address_is_kept_anywhere():
    lim, _ = make()
    ip = "203.0.113.77"
    lim.settle(lim.admit(ip), 2_000)
    state = repr(vars(lim)) + repr(lim.snapshot())
    assert ip not in state
    assert lim.visitor(ip) != ip and len(lim.visitor(ip)) == 16
    # a fresh process gets a fresh key, so the same address cannot be linked
    assert Limits().visitor(ip) != lim.visitor(ip)


def test_refusals_do_not_count():
    lim, clock = make(per_ip_per_minute=1)
    lim.admit("a")
    for _ in range(5):
        with pytest.raises(Refused):
            lim.admit("a")
    assert lim.snapshot()["questions_today"] == 1


# --- the app's side: length, the visitor's address, what errors say ----------

app = pytest.importorskip("app")


def request_from(peer, forwarded=None):
    from starlette.requests import Request
    headers = [(b"x-forwarded-for", forwarded.encode())] if forwarded else []
    return Request({"type": "http", "headers": headers,
                    "client": (peer, 5000)})


def test_question_length_is_capped_with_a_readable_message():
    from fastapi import HTTPException
    ok = app.clean_question(app.Question(question="  x" * 1 + " "))
    assert ok == "x"
    with pytest.raises(HTTPException) as e:
        app.clean_question(app.Question(question="a" * 301))
    assert e.value.status_code == 422
    assert "300 characters" in e.value.detail


def test_forwarded_for_is_ignored_without_a_trusted_proxy(monkeypatch):
    monkeypatch.setattr(app, "TRUSTED_PROXY_HOPS", 0)
    assert app.client_ip(request_from("10.0.0.1", "6.6.6.6")) == "10.0.0.1"


def test_a_spoofed_forwarded_for_entry_is_not_believed(monkeypatch):
    # the visitor wrote "6.6.6.6"; the one trusted proxy appended the real
    # address, so the real one is the last entry, not the first
    monkeypatch.setattr(app, "TRUSTED_PROXY_HOPS", 1)
    req = request_from("10.0.0.1", "6.6.6.6, 198.51.100.7")
    assert app.client_ip(req) == "198.51.100.7"


def test_provider_errors_never_reach_a_visitor(monkeypatch):
    monkeypatch.setattr(app, "HOSTED", True)
    monkeypatch.setattr(app, "LIMITS", Limits())
    limited = app.pipeline.RateLimited(
        "Groq rate limit reached ... organization `org_SECRET123` ...")
    limited.retry_after = 900
    message = app.public_error(limited)
    assert "org_" not in message and "Groq" not in message
    with pytest.raises(Refused):            # and admission stops meanwhile
        app.LIMITS.admit("1.2.3.4")
    other = app.public_error(RuntimeError("Groq returned HTTP 500 for x"))
    assert "Groq" not in other and "HTTP" not in other


# --- the key cannot travel with the code ---------------------------------------

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


@pytest.mark.parametrize("ignore_file", [".gitignore", ".dockerignore",
                                         ".gcloudignore"])
def test_env_file_is_excluded_from_every_upload(ignore_file):
    lines = [l.strip() for l in open(os.path.join(ROOT, ignore_file))]
    assert ".env" in lines


def test_dockerfile_never_copies_the_env_file_or_sets_the_key():
    text = open(os.path.join(ROOT, "Dockerfile")).read()
    assert ".env" not in text.replace(".dockerignore keeps .env", "")
    assert "GROQ_API_KEY" not in text
    assert "--no-access-log" in text
