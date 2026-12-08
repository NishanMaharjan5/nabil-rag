"""
Presentation helpers for the demo page. Display only.

Nothing here feeds retrieval, the gate or generation, and nothing here is
measured. It lives in its own dependency-free module so the unit tests -- and
CI, which deliberately installs no model stack -- can test it without
importing the server.
"""

import re


NAV_PHRASE = re.compile(
    r"\b(?:learn more|quick view|click here|apply now|read more)\b", re.I)
NAV_IN_PARENS = re.compile(
    r"\(\s*(?:learn more|quick view|click here|apply now|read more)\s*\)", re.I)


def _norm(line):
    return re.sub(r"\s+", " ", line).strip().lower()


def clean_snippet(text, title="", limit=180):
    """A passage's text, tidied for a two-line card. Display only.

    Two kinds of noise, both real text on the bank's page that only wastes the
    two lines a card has:

    - A leading heading the next line repeats. The extractor emits "Nabil
      Instant Gold Loan" and then "Nabil Instant Gold Loan provides...", which
      reads as a stutter. A leading line that is just the card's own title is
      dropped too -- but not when the line below is a lowercase continuation,
      because then the "heading" is the subject of a sentence split across two
      lines ("Nabil Dhukka Sun Kharid Karja" / "is a convenient gold loan..."),
      and dropping it leaves a sentence with no subject.
    - Navigation: lines that are only "Learn More", "Quick View", "Click here"
      and the like, and those phrases in parentheses -- "Open an account
      online ( Click here )". Mid-sentence uses are left alone, since cutting
      "click here" out of "please click here to apply" breaks the sentence.

    The passage the model reads, and everything measured, are untouched.
    """
    lines = [ln for ln in text.split("\n") if ln.strip()]
    title_bits = {_norm(t) for t in re.split(r"\s[-|]\s", title or "") if t.strip()}

    while len(lines) > 1:
        first, nxt = _norm(lines[0]), lines[1].strip()
        heading_like = len(first) <= 80 and not first.endswith((".", "!", "?"))
        continues = nxt[:1].islower()
        if heading_like and (first in _norm(nxt)
                             or (first in title_bits and not continues)):
            lines.pop(0)
            continue
        break

    kept = []
    for line in lines:
        if not NAV_PHRASE.sub("", line).strip(" -|·•,."):
            continue                        # the whole line is navigation
        kept.append(NAV_IN_PARENS.sub("", line))
    flat = " ".join(" ".join(kept).split())
    flat = re.sub(r"\s+([.,;:])", r"\1", flat)
    return flat[:limit] + ("…" if len(flat) > limit else "")
