"""
Where does each number in an answer come from?

    python numeric_trace.py                 # the v2 hand-graded answers

For every number in an answer, say whether it appears in a passage the answer
CITED, only in some other passage that was RETRIEVED, or in NONE of them.
The last case is the interesting one: a figure with no source in anything the
model was shown.

This is a measurement, not a guard. Nothing in the pipeline calls it. The
question it exists to answer is whether "number in no passage" would have
caught the two answers the hand grading marked wrong.

Reuses numeric_check.numbers_in(), which strips URLs and citation markers
before extracting figures, so [2] and a URL's digits are not counted as
claims. Normalisation there makes "2.80" and "2.8", "25,000" and "25000",
"05" and "5" the same number.
"""

import json
import os
import re
import sys

from answer import normalise_citations
from numeric_check import numbers_in

SHEET = os.path.join("data", "hand_grade_sheet_v2.json")
GRADES = os.path.join("data", "hand_grades_v2.json")

# A bare year is rarely a claim the customer acts on, and counting them
# drowns the signal. Reported separately, not dropped.
CONTEXT_ONLY = re.compile(r"^(19|20)\d\d$")

# Two kinds of digit are not claims at all, and the first version of this
# checker reported both as fabricated figures:
#   - a step number in the answer's own list ("1. Open the app", "Step 3:")
#   - a citation ("passage 4", "[source: passage 3]", "[2]")
# The enumeration case produced seven false alarms on q14 alone.
# (?!\d) matters: without it this matched "2." at the start of a line holding
# "2.75" and ate the integer part of every line-leading decimal. In this
# corpus rates sit on their own line ("Interest Rate\n2.75"), so that silently
# hid five real figures and reported them as having no source.
ENUMERATION = re.compile(r"(?m)^\s*(?:-\s*)?(?:step\s*)?\d+\s*[.):](?!\d)", re.I)
STEP_WORD = re.compile(r"\bstep\s+\d+\b", re.I)


def strip_non_claims(text):
    """Remove citations and list numbering before looking for figures."""
    # normalise_citations turns "passage 4" and "[source: passage 3]" into
    # [4] and [3]; numbers_in() then strips bracketed markers itself
    text = normalise_citations(text or "")
    text = STEP_WORD.sub(" ", text)
    return ENUMERATION.sub(" ", text)


def numbers_of(text):
    """Normalised numbers in a piece of text, as a set."""
    tokens, _ = numbers_in(strip_non_claims(text))
    return {norm for _, norm, _ in tokens}


def trace(item):
    cited = [p for p in item["passages"] if p.get("cited")]
    other = [p for p in item["passages"] if not p.get("cited")]
    in_cited = set().union(*(numbers_of(p["text"]) for p in cited)) if cited else set()
    in_other = set().union(*(numbers_of(p["text"]) for p in other)) if other else set()

    rows = []
    for raw, n, _ in numbers_in(strip_non_claims(item["answer"]))[0]:
        where = ("cited" if n in in_cited
                 else "retrieved" if n in in_other else "none")
        rows.append({"number": raw, "normalised": n, "where": where,
                     "context_only": bool(CONTEXT_ONLY.match(n))})
    return rows


def main():
    sheet = {i["qid"]: i for i in json.load(open(SHEET, encoding="utf-8"))["items"]}
    grades = {g["qid"]: g for g in json.load(open(GRADES, encoding="utf-8"))["grades"]}

    totals = {"cited": 0, "retrieved": 0, "none": 0}
    flagged = []
    print(f"{'qid':5} {'grade':8} {'cited':>6} {'retr':>5} {'none':>5}  numbers with no source")
    print("-" * 78)
    for qid in sorted(sheet, key=lambda q: int(q[1:])):
        item = sheet[qid]
        if not item["answered"]:
            continue
        rows = trace(item)
        count = {k: sum(1 for r in rows if r["where"] == k) for k in totals}
        for k in totals:
            totals[k] += count[k]
        orphans = [r["number"] for r in rows
                   if r["where"] == "none" and not r["context_only"]]
        if orphans:
            flagged.append((qid, grades[qid]["grade"], orphans))
        print(f"{qid:5} {grades[qid]['grade']:8} {count['cited']:>6} "
              f"{count['retrieved']:>5} {count['none']:>5}  "
              f"{', '.join(orphans) if orphans else ''}")

    print("-" * 78)
    total = sum(totals.values())
    print(f"numbers across the answered items: {total}")
    for k, label in (("cited", "in a cited passage"),
                     ("retrieved", "only in another retrieved passage"),
                     ("none", "in no passage at all")):
        print(f"  {label:36} {totals[k]:>4}  "
              f"{totals[k]/total:.1%}" if total else "")

    wrong = [q for q, g in grades.items() if g["grade"] == "wrong"]
    caught = [q for q, _, _ in flagged if q in wrong]
    print(f"\nhand-graded wrong: {sorted(wrong)}")
    print(f"of those, flagged by 'number in no passage': {sorted(caught) or 'NONE'}")
    print(f"flagged but not graded wrong (false alarms): "
          f"{sorted(q for q, g, _ in flagged if q not in wrong) or 'none'}")
    return flagged


if __name__ == "__main__":
    sys.exit(0 if main() is not None else 1)
