"""
Admission control for the public demo: per-visitor and site-wide limits.

Every number here is sized against Groq's free tier for openai/gpt-oss-120b,
measured where it could be:

    requests per day      1,000     confirmed from Groq's response headers
    tokens per minute     8,000     confirmed from Groq's response headers
    tokens per day      200,000     Groq's published table; NOT confirmed by
                                    a header, so the budget below stays well
                                    under it rather than near it

and against what a question actually costs, measured over the frozen 50
(Phase 8): median 2,711 tokens, max 3,534; a refusal ~1,450 (gate only).

Two site-wide limits protect the shared key; two per-visitor limits stop one
visitor spending everyone's allowance:

    DAILY_TOKEN_BUDGET    140,000  70% of the unconfirmed daily limit: about
                                   50 answered questions a day
    DAILY_QUESTION_CAP        300  each question is at most 2 requests, so
                                   <= 600 of the 1,000 a day
    MINUTE_TOKEN_BUDGET     7,500  of 8,000 a minute: exactly two worst-case
                                   reservations (2 x 3,600) fit, and two
                                   worst-case questions really cost 7,068 --
                                   so about 2 questions a minute, site-wide
    PER_IP_PER_MINUTE           4
    PER_IP_PER_DAY             20  under the site's ~50, so one visitor
                                   cannot use the whole day

Each is an environment variable of the same name.

Privacy: no IP address is stored. A visitor is counted under an HMAC of their
address, keyed with 32 random bytes generated when the process starts and
never written anywhere, so a count cannot be turned back into an address --
not from a log, not from memory after a restart. Everything lives in memory,
nothing is written to disk, and the counts for a day are dropped when it ends.
Questions are not stored at all.

A question is admitted with a token *reservation* (the worst case seen), and
settled to what it actually used when it finishes, so concurrent questions
cannot overspend a minute between being admitted and being counted.
"""

import hashlib
import hmac
import os
import threading
import time
from collections import deque
from datetime import datetime, timedelta, timezone

NEPAL = timezone(timedelta(hours=5, minutes=45))


def _env_int(name, default):
    try:
        return int(os.environ.get(name, "") or default)
    except ValueError:
        return default


class Refused(Exception):
    """A limit was hit. `message` is written for the visitor."""

    def __init__(self, message, retry_after):
        super().__init__(message)
        self.message = message
        self.retry_after = max(1, int(retry_after))


class Ticket:
    def __init__(self, visitor, reserved, at):
        self.visitor = visitor
        self.reserved = reserved
        self.at = at
        self.settled = False


class Limits:
    RESERVE_TOKENS = 3_600          # the most one question has cost, rounded up

    def __init__(self, clock=time.time, **overrides):
        def setting(name, default):
            return overrides.get(name.lower(), _env_int(name, default))
        self.per_ip_minute = setting("PER_IP_PER_MINUTE", 4)
        self.per_ip_day = setting("PER_IP_PER_DAY", 20)
        self.day_questions = setting("DAILY_QUESTION_CAP", 300)
        self.day_tokens = setting("DAILY_TOKEN_BUDGET", 140_000)
        self.minute_tokens = setting("MINUTE_TOKEN_BUDGET", 7_500)
        self.clock = clock
        self._key = os.urandom(32)
        self._lock = threading.Lock()
        self._day = None
        self._reset_day()
        self._recent = deque()          # (time, ticket) for the minute window
        self._visitor_recent = {}       # visitor -> deque of times
        self._blocked_until = 0.0       # set when Groq itself refuses

    # --- bookkeeping ---------------------------------------------------------

    def visitor(self, ip):
        return hmac.new(self._key, (ip or "?").encode(), hashlib.sha256).hexdigest()[:16]

    def _today(self, now):
        return datetime.fromtimestamp(now, timezone.utc).date()

    def _reset_day(self):
        self._day_count = 0
        self._day_used = 0
        self._visitor_day = {}

    def _roll(self, now):
        today = self._today(now)
        if today != self._day:
            self._day = today
            self._reset_day()
        while self._recent and now - self._recent[0][0] >= 60:
            self._recent.popleft()
        for v in list(self._visitor_recent):
            q = self._visitor_recent[v]
            while q and now - q[0] >= 60:
                q.popleft()
            if not q:
                del self._visitor_recent[v]

    def _minute_used(self):
        return sum(t.reserved for _, t in self._recent)

    def _seconds_to_midnight_utc(self, now):
        tomorrow = datetime.combine(self._today(now) + timedelta(days=1),
                                    datetime.min.time(), timezone.utc)
        return (tomorrow.timestamp() - now), tomorrow

    # --- the interface -------------------------------------------------------

    def admit(self, ip):
        """A Ticket, or Refused with a message for the visitor."""
        with self._lock:
            now = self.clock()
            self._roll(now)
            v = self.visitor(ip)

            if now < self._blocked_until:
                raise Refused("The demo has reached its free allowance with "
                              "the model provider for now. Please try again "
                              "later.", self._blocked_until - now)

            wait, tomorrow = self._seconds_to_midnight_utc(now)
            if (self._day_count >= self.day_questions
                    or self._day_used + self.RESERVE_TOKENS > self.day_tokens):
                local = tomorrow.astimezone(NEPAL).strftime("%-I:%M %p")
                raise Refused("The demo has used today's free allowance. It "
                              f"resets at midnight UTC ({local} Nepal time).",
                              wait)
            if self._visitor_day.get(v, 0) >= self.per_ip_day:
                raise Refused(f"You've asked {self.per_ip_day} questions today, "
                              "the daily limit for one visitor. Thank you for "
                              "trying it — please come back tomorrow.", wait)
            mine = self._visitor_recent.get(v, deque())
            if len(mine) >= self.per_ip_minute:
                retry = 60 - (now - mine[0])
                raise Refused("That's a lot of questions in a minute. Please "
                              f"wait about {int(retry) + 1} seconds.", retry)
            if self._minute_used() + self.RESERVE_TOKENS > self.minute_tokens:
                retry = 60 - (now - self._recent[0][0]) if self._recent else 60
                raise Refused("The demo is busy with other visitors' questions. "
                              f"Please try again in about {int(retry) + 1} "
                              "seconds.", retry)

            ticket = Ticket(v, self.RESERVE_TOKENS, now)
            self._recent.append((now, ticket))
            self._visitor_recent.setdefault(v, deque()).append(now)
            self._visitor_day[v] = self._visitor_day.get(v, 0) + 1
            self._day_count += 1
            self._day_used += self.RESERVE_TOKENS
            return ticket

    def settle(self, ticket, tokens):
        """Replace the reservation with what the question really used.

        `tokens=None` (unknown, e.g. it failed part-way) keeps the
        reservation: overcounting is the safe direction.
        """
        with self._lock:
            if ticket.settled or tokens is None:
                ticket.settled = True
                return
            ticket.settled = True
            if self._today(ticket.at) == self._day:
                self._day_used += tokens - ticket.reserved
            ticket.reserved = tokens

    def block_for(self, seconds):
        """The provider refused outright (a daily 429): stop admitting."""
        with self._lock:
            self._blocked_until = max(self._blocked_until,
                                      self.clock() + max(60, seconds))

    def snapshot(self):
        """Aggregate counts only -- nothing per visitor -- for /health."""
        with self._lock:
            now = self.clock()
            self._roll(now)
            return {"questions_today": self._day_count,
                    "tokens_today": self._day_used,
                    "daily_token_budget": self.day_tokens,
                    "daily_question_cap": self.day_questions}
