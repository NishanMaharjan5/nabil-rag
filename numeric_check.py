"""
Numeric fidelity: do the figures in an answer appear in its own sources?

Usage:
    python numeric_check.py [path/to/answer_results.json]

(Named numeric_check, not numbers: a module called `numbers` shadows the
standard library's, which numpy imports, and breaks every import downstream.)

This is the mechanical half of numeric accuracy. It answers one question
precisely: is every number the answer states present, digit for digit, in the
passages that answer was written from? A number that is absent is fabricated
or garbled, which is decidable without judgement.

It deliberately does NOT claim to measure whether a number is *right*. A
figure can be copied correctly out of the passages and still be attached to
the wrong product — the flattened rate tables in this corpus make that the
likely failure, not invented digits. That half needs reading, and is reported
separately from this script's output.

Numbers inside URLs and inside bracketed citation markers are ignored (they
are pointers, not claims). Years,
percentages and amounts are compared after stripping thousands separators and
trailing zeros, so 2.80 matches 2.8 and 25,000 matches 25000.
"""

import json
import os
import re
import sys

from search import chunks_by_id, rehydrate

URL = re.compile(r"https?://[^\s\]\)]+")
# bracketed citation markers — "[passage 3]", "[2][3]", "[1]". These are
# pointers, not claims, and counting their digits as stated figures would
# inflate both the numerator and the denominator.
CITATION = re.compile(r"\[\s*(?:[Pp]assages?\s*)?[\d,\s]*\]")
# a number, with the word or symbol around it kept for context
NUMBER = re.compile(r"(?<![\w.])(\d[\d,]*(?:\.\d+)?)(?![\w])")


def normalise(tok):
    """'2.80' -> '2.8', '25,000' -> '25000', '05' -> '5', '0.75' -> '0.75'.

    Leading zeros are stripped on integers so a time written '05:30' in a
    source matches '5:30' in an answer — otherwise the check reports a
    fabrication that is really a formatting difference. Decimals keep their
    leading zero, because 0.75 and .75 are the same number and both should
    normalise to '0.75' rather than to '75'.
    """
    tok = tok.replace(",", "")
    if "." in tok:
        whole, _, frac = tok.partition(".")
        whole = whole.lstrip("0") or "0"
        frac = frac.rstrip("0")
        return f"{whole}.{frac}" if frac else whole
    return tok.lstrip("0") or "0"


def numbers_in(text):
    """Numeric tokens in text, excluding anything inside a URL."""
    stripped = CITATION.sub(" ", URL.sub(" ", text))
    return [(m.group(1), normalise(m.group(1)), m.start()) for m in
            NUMBER.finditer(stripped)], stripped


def source_numbers(hits):
    """Every numeric token across the passages, normalised, as a set."""
    found = set()
    for _, m in hits:
        for raw in NUMBER.findall(m["text"]):
            found.add(normalise(raw))
    return found


def main(path=os.path.join("data", "answer_results.json")):
    run = json.load(open(path, encoding="utf-8"))
    answered = [r for r in run["results"] if r["gate"]["answers_question"]]
    by_id = chunks_by_id()

    with_numbers, total, present, absent = [], 0, 0, []
    for r in answered:
        toks, stripped = numbers_in(r["answer"])
        if not toks:
            continue
        with_numbers.append(r["qid"])
        in_sources = source_numbers(rehydrate(r["retrieved"], by_id))
        for raw, norm, pos in toks:
            total += 1
            context = stripped[max(0, pos - 45):pos + len(raw) + 35]
            context = " ".join(context.split())
            if norm in in_sources:
                present += 1
            else:
                absent.append((r["qid"], r["category"], raw, context))

    print(f"run: {run['model']}  ({path})")
    print(f"answered questions:           {len(answered)}")
    print(f"answers containing a number:  {len(with_numbers)} "
          f"({len(with_numbers) / len(answered):.0%})")
    print(f"  {' '.join(with_numbers)}")
    print(f"\nnumeric tokens stated:        {total}")
    print(f"  present in own sources:     {present} ({present / total:.1%})")
    print(f"  NOT in own sources:         {len(absent)}")
    for qid, cat, raw, context in absent:
        print(f"    {qid} [{cat}] {raw!r} — …{context}…")
    print("\nPresence is a necessary condition, not sufficient: a number can be "
          "\ncopied correctly and attached to the wrong product. That is graded "
          "\nby reading, not here.")


if __name__ == "__main__":
    main(*sys.argv[1:2])
