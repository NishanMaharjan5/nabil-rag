"""
LLM-as-judge for answer correctness, plus agreement against hand grades.

Usage:
    python judge.py --sample [N]      pick/extend the sample to N (default 15)
    python judge.py --run             run the judge over every answered question
    python judge.py --run2            run the two-call judge over the sample
    python judge.py --ingest FILE     read pasted hand grades, normalise, validate
    python judge.py --agreement [FILE]
                                      compare a judge run against
                                      data/hand_grades.json

The judge sees the question, the retrieved passages and the answer. It does
NOT see the eval set's expected_url, the hand grades, or whether retrieval
found an acceptable source — it grades the answer against the sources the
answer was actually given, which is the only thing the generation step could
have used.

Four labels, same as the hand grading:

    correct              answers the question, and every claim is supported
                         by the passages
    partially_correct    what it says is supported, but it answers only part
                         of the question, or hedges on something the passages
                         do in fact contain
    wrong                contradicts the passages, or misattributes a fact
                         (e.g. quotes one product's rate as another's), or
                         answers a different question
    unsupported          makes a claim that is not in the passages at all

The judge runs on the same model as answer.py by default, which is the point:
a 7B model grading a 7B model is cheap and may well be unusable. Agreement
against the hand grades is what decides, and if it is poor the judge is not
used. Swap it with --model.
"""

import argparse
import json
import os
import re
import statistics
import time

import answer as pipeline
from search import chunks_by_id, rehydrate

LABELS = ("correct", "partially_correct", "wrong", "unsupported")

RUN_FILE = os.path.join("data", "answer_results.json")
SAMPLE_FILE = os.path.join("data", "hand_grade_sheet.json")
HAND_FILE = os.path.join("data", "hand_grades.json")
JUDGE_FILE = os.path.join("data", "judge_grades.json")

JUDGE_SCHEMA = {
    "type": "object",
    "properties": {
        "label": {"type": "string", "enum": list(LABELS)},
        "reason": {"type": "string"},
    },
    "required": ["label", "reason"],
    "additionalProperties": False,
}

JUDGE_SYSTEM = """You grade a customer-service answer against the source \
passages it was written from. You are checking faithfulness and completeness, \
not style.

Use exactly one label:

- correct: the answer addresses what was asked, and every factual claim in it \
is stated in the passages.
- partially_correct: everything the answer says is supported, but it covers \
only part of the question, or it says the passages do not contain something \
that they do contain.
- wrong: the answer contradicts the passages, or it misattributes a fact — \
for example it quotes a figure that the passages give for one product as if \
it applied to another, or as if a product-specific figure were a general one.
- unsupported: the answer states something that does not appear in the \
passages at all.

Judge only against the passages shown. Do not use your own knowledge of \
banking, of Nepal, or of what this bank's website probably says. A claim you \
believe is true in the real world but cannot find in the passages is \
unsupported.

Check numbers digit by digit, and check what each number is attached to. A \
rate, fee, age or amount that appears in the passages but describes a \
different product than the answer claims is wrong, not correct.

"I don't have information on that" is not graded here; only answers are."""


def judge_one(question, hits, text):
    prompt = (f"Customer question:\n{question}\n\n"
              f"Source passages the answer was written from:\n"
              f"{pipeline.format_passages(hits)}\n\n"
              f"Answer to grade:\n{text}")
    (out, usage, seconds), _ = pipeline.call_model(
        JUDGE_SYSTEM, prompt, schema=JUDGE_SCHEMA, effort="low")
    try:
        verdict = json.loads(out)
    except json.JSONDecodeError as e:
        # Counted, never retried — same rule as the gate. How often a small
        # model fails to hold the schema is a finding, not a bug to paper over.
        return {"label": None, "reason": f"judge output unparseable ({e})",
                "raw": out[:300], "parse_failed": True, "seconds": seconds}
    if verdict.get("label") not in LABELS:
        return {"label": None, "reason": "judge label not in the enum",
                "raw": out[:300], "parse_failed": True, "seconds": seconds}
    verdict["parse_failed"] = False
    verdict["seconds"] = seconds
    return verdict


def load_run(path=RUN_FILE):
    run = json.load(open(path, encoding="utf-8"))
    answered = [r for r in run["results"] if r["gate"]["answers_question"]]
    return run["model"], answered


def hits_of(record, by_id=None):
    """Rebuild the (score, meta) pairs the generation step was given."""
    return rehydrate(record["retrieved"], by_id)


def numeric(record):
    """Does this answer state a figure? (Citations and URLs excluded.)"""
    from numeric_check import numbers_in
    return bool(numbers_in(record["answer"])[0])


def cmd_sample(n=15):
    """Pick (or extend) the hand-grading sample.

    Deterministic — no RNG — so the sheet can be regenerated and every choice
    audited. Two phases, because the sample grew after the first 15 were
    already graded:

    Phase 1 (n=15): q38 plus every answered fees question, which the grading
    plan required because fees is where the flattened rate tables live, then
    round-robin over the other categories.

    Phase 2 (n=25): the first 15 are kept exactly as they were. The 10
    additions are allocated to the categories most under-represented relative
    to how many answers each has, and inside each category the numeric answers
    are taken first — q38, the one misattribution found by hand, was numeric,
    so numbers are where the judge most needs checking. Ties break on qid.

    The sample is therefore NOT representative of the 39: fees is deliberately
    over-weighted. It is built to measure judge agreement, not to estimate a
    correctness rate.
    """
    _, answered = load_run()
    by_qid = {r["qid"]: r for r in answered}

    existing = []
    if os.path.exists(SAMPLE_FILE):
        existing = [g["qid"] for g in
                    json.load(open(SAMPLE_FILE, encoding="utf-8"))["grades"]]
        existing = [q for q in existing if q in by_qid]

    if not existing:
        forced = ["q38"] + [r["qid"] for r in answered if r["category"] == "fees"]
        picked = []
        for qid in forced:
            if qid in by_qid and qid not in picked:
                picked.append(qid)
        rest = {}
        for r in answered:
            if r["qid"] not in picked:
                rest.setdefault(r["category"], []).append(r["qid"])
        for cat in rest:
            rest[cat].sort()
        while len(picked) < n and any(rest.values()):
            for cat in sorted(rest):
                if rest[cat] and len(picked) < n:
                    picked.append(rest[cat].pop(0))
        picked = picked[:n]
    else:
        picked = list(existing)
        # how many of each category are still ungraded, and how short of
        # proportional representation each category is
        pool = {}
        for r in answered:
            if r["qid"] not in picked:
                pool.setdefault(r["category"], []).append(r)
        for cat in pool:  # numeric answers first, then by qid
            pool[cat].sort(key=lambda r: (not numeric(r), r["qid"]))
        total = len(answered)
        while len(picked) < n and any(pool.values()):
            # pick the category whose share of the sample most lags its share
            # of the answered set
            def deficit(cat):
                have = sum(1 for q in picked if by_qid[q]["category"] == cat)
                want = sum(1 for r in answered if r["category"] == cat)
                return have / want
            cat = min((c for c in pool if pool[c]), key=lambda c: (deficit(c), c))
            picked.append(pool[cat].pop(0)["qid"])

    sheet = [{"qid": q, "category": by_qid[q]["category"],
              "question": by_qid[q]["question"],
              "answer": by_qid[q]["answer"],
              "sources": [h["url"] for h in by_qid[q]["retrieved"]],
              "numeric": numeric(by_qid[q]),
              "grade": None} for q in picked]
    json.dump({"labels": list(LABELS), "grades": sheet},
              open(SAMPLE_FILE, "w"), indent=1)
    added = [r for r in sheet if r["qid"] not in existing]
    print(f"{len(sheet)} questions in {SAMPLE_FILE} "
          f"({len(existing)} kept, {len(added)} added)")
    for row in added:
        print(f"  + {row['qid']} [{row['category']:11}] "
              f"{'numeric' if row['numeric'] else '       '}")


def cmd_run():
    model, answered = load_run()
    print(f"judging {len(answered)} answers from a {model} run\n"
          f"judge model: {pipeline.MODEL}\n")
    by_id = chunks_by_id()
    grades, t0 = [], time.perf_counter()
    for r in answered:
        v = judge_one(r["question"], hits_of(r, by_id), r["answer"])
        grades.append({"qid": r["qid"], "category": r["category"], **v})
        print(f"  {r['qid']} [{r['category']:11}] "
              f"{str(v['label']):18} {v['seconds']:5.1f}s  {v['reason'][:70]}")
    bad = [g for g in grades if g["parse_failed"]]
    print(f"\njudge JSON unparseable: {len(bad)}/{len(grades)}")
    for g in bad:
        print(f"  {g['qid']}: {g['reason']}  raw={g.get('raw','')[:100]!r}")
    print(f"total {time.perf_counter() - t0:.0f}s, "
          f"median {statistics.median(g['seconds'] for g in grades):.1f}s each")
    json.dump({"judge_model": pipeline.MODEL, "graded_run": model,
               "grades": grades}, open(JUDGE_FILE, "w"), indent=1)
    print(f"written to {JUDGE_FILE}")


ALIASES = {
    "correct": "correct", "right": "correct", "ok": "correct",
    "partially correct": "partially_correct", "partially_correct":
        "partially_correct", "partial": "partially_correct",
    "partially": "partially_correct", "part correct": "partially_correct",
    "wrong": "wrong", "incorrect": "wrong",
    "unsupported": "unsupported", "unsupported-by-sources": "unsupported",
    "unsupported by sources": "unsupported", "unsourced": "unsupported",
}


JUDGE2_FILE = os.path.join("data", "judge_grades_v2.json")

# ---------------------------------------------------------------------------
# Judge v2: two binary calls, labels derived mechanically
#
# v1 asked for one four-way label and scored kappa 0.167 against 25 hand
# grades. Its failure had a shape: it checked faithfulness and ignored
# coverage, and never once used partially_correct. So the judgment is split
# into the two questions it was conflating, each a yes/no with its own call
# and its own schema, and the four labels are computed from the answers
# instead of being asked for.
#
# One principled redesign, one measurement. The same 25 hand grades are the
# yardstick a second time, which makes the result weaker evidence than the
# first run -- see the README.
# ---------------------------------------------------------------------------

FAITHFUL_SCHEMA = {
    "type": "object",
    "properties": {
        "faithful": {"type": "boolean"},
        "problem": {"type": "string",
                    "enum": ["none", "contradicted", "misattributed",
                             "absent"]},
        "reason": {"type": "string"},
    },
    "required": ["faithful", "problem", "reason"],
    "additionalProperties": False,
}

FAITHFUL_SYSTEM = """You check one thing: is every factual claim in the \
answer stated in the source passages, and attached to the right product?

Answer faithful=true if every claim is in the passages and describes the \
thing the answer says it describes. Answer faithful=false otherwise, and say \
which kind of problem it is:

- contradicted: a claim conflicts with what a passage says.
- misattributed: the figure or rule is in the passages, but it belongs to a \
different product, currency, account type or scheme than the answer attaches \
it to -- or a product-specific figure is stated as a general one.
- absent: a claim does not appear in the passages at all.

Check numbers digit by digit, and check what each number is attached to.

Judge only against the passages shown. Do not use your own knowledge of \
banking, of Nepal, or of what this bank's website probably says.

Do NOT judge whether the answer is complete. If the answer leaves something \
out, or says the passages do not cover something, that is a coverage \
question and is checked separately. An answer that states only part of what \
the passages contain is still faithful, as long as the part it states is \
right."""

COMPLETE_SCHEMA = {
    "type": "object",
    "properties": {
        "requirements": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "item": {"type": "string"},
                    "in_passages": {"type": "boolean"},
                    "in_answer": {"type": "boolean"},
                },
                "required": ["item", "in_passages", "in_answer"],
                "additionalProperties": False,
            },
        },
    },
    "required": ["requirements"],
    "additionalProperties": False,
}

COMPLETE_SYSTEM = """You check one thing: does the answer include everything \
the question asks for that the passages actually contain?

Work in two steps.

1. List what the question requires -- one item per distinct piece of \
information a complete answer would state. Be concrete: a specific fee, a \
threshold, a document, a step, a time limit, an eligibility rule. Do not \
invent requirements the question does not ask for.

2. For each item, say whether the passages contain it (in_passages) and \
whether the answer states it (in_answer).

Judge only against the passages shown. An item the question asks for but the \
passages do not contain is in_passages=false -- the answer cannot be blamed \
for omitting it, and you should still list it.

If the answer says the passages do not cover something that they do cover, \
that item is in_passages=true and in_answer=false.

Do not judge whether the answer's claims are correct; that is checked \
separately."""


def judge_two(question, hits, text):
    """Two binary calls; the four-way label is computed, never asked for."""
    passages = pipeline.format_passages(hits)
    prompt = (f"Customer question:\n{question}\n\n"
              f"Source passages the answer was written from:\n{passages}\n\n"
              f"Answer to check:\n{text}")
    out = {"seconds": 0.0, "parse_failed": False}

    (raw, _, s1), _ = pipeline.call_model(
        FAITHFUL_SYSTEM, prompt, schema=FAITHFUL_SCHEMA, effort="low")
    out["seconds"] += s1
    try:
        faith = json.loads(raw)
        assert isinstance(faith.get("faithful"), bool)
    except (json.JSONDecodeError, AssertionError) as e:
        return {**out, "label": None, "parse_failed": True,
                "reason": f"faithfulness output unparseable ({e})",
                "raw": raw[:300]}

    (raw, _, s2), _ = pipeline.call_model(
        COMPLETE_SYSTEM, prompt, schema=COMPLETE_SCHEMA, effort="low")
    out["seconds"] += s2
    try:
        comp = json.loads(raw)
        reqs = comp["requirements"]
        assert isinstance(reqs, list)
    except (json.JSONDecodeError, KeyError, AssertionError) as e:
        return {**out, "label": None, "parse_failed": True,
                "reason": f"completeness output unparseable ({e})",
                "raw": raw[:300]}

    # derived, not asked for: a gap is an item the passages have and the
    # answer does not state
    missing = [r["item"] for r in reqs
               if r.get("in_passages") and not r.get("in_answer")]
    complete = not missing

    if not faith["faithful"]:
        label = "unsupported" if faith.get("problem") == "absent" else "wrong"
    else:
        label = "correct" if complete else "partially_correct"

    return {**out, "label": label, "faithful": faith["faithful"],
            "problem": faith.get("problem"), "complete": complete,
            "missing": missing, "requirements": reqs,
            "reason": (faith["reason"] if not faith["faithful"]
                       else ("complete" if complete
                             else "omits: " + "; ".join(missing)))}


def cmd_run2(only_sampled=True):
    """Run the two-call judge. Default scope is the hand-graded sample only:
    the point of this run is the agreement figure, and running the other 14
    would spend inference on numbers nothing can check."""
    model, answered = load_run()
    if only_sampled:
        keep = {g["qid"] for g in
                json.load(open(SAMPLE_FILE, encoding="utf-8"))["grades"]}
        answered = [r for r in answered if r["qid"] in keep]
    print(f"judging {len(answered)} answers from a {model} run\n"
          f"judge model: {pipeline.MODEL} (two calls per answer)\n")
    by_id = chunks_by_id()
    grades, t0 = [], time.perf_counter()
    for r in answered:
        v = judge_two(r["question"], hits_of(r, by_id), r["answer"])
        grades.append({"qid": r["qid"], "category": r["category"], **v})
        print(f"  {r['qid']} [{r['category']:11}] {str(v['label']):18}"
              f"{v['seconds']:5.1f}s  {v['reason'][:62]}")
    bad = [g for g in grades if g["parse_failed"]]
    print(f"\njudge JSON unparseable: {len(bad)}/{len(grades)}")
    for g in bad:
        print(f"  {g['qid']}: {g['reason']}  raw={g.get('raw','')[:100]!r}")
    print(f"total {time.perf_counter() - t0:.0f}s, "
          f"median {statistics.median(g['seconds'] for g in grades):.1f}s each")
    json.dump({"judge_model": pipeline.MODEL, "graded_run": model,
               "design": "two binary calls, label derived",
               "grades": grades}, open(JUDGE2_FILE, "w"), indent=1)
    print(f"written to {JUDGE2_FILE}")


QID = re.compile(r"\b([Qq]\d+)\b")
INDEX = re.compile(r"\s*\d*\s*[.)]?\s*")   # a list number ahead of the qid


def split_label(rest):
    """The longest label alias `rest` starts with, and whatever follows it.

    Hand grades arrive as "q14 correct", as "q14 partially correct", and as a
    pasted table row whose fourth column is the grader's reason. Trying the
    longest alias first means "partially correct" is never read as "correct"
    with a reason that begins "correct".
    """
    probe = rest.strip().lstrip(":-|\t ").strip()
    low = probe.lower()
    for alias in sorted(ALIASES, key=len, reverse=True):
        if not low.startswith(alias):
            continue
        tail = probe[len(alias):]
        if tail[:1].isalnum() or tail[:1] == "_":
            continue                      # "correct" must not match "correctly"
        return ALIASES[alias], tail.lstrip(" \t:;.|-\u2013\u2014").strip()
    return None, None


def cmd_ingest(path):
    """Parse hand grades as pasted, and keep the grader's reasons.

    Tolerates the shapes a person actually pastes: "q14 correct" one per line,
    the spellings ("partially correct", "partial", "incorrect"), bullets, and
    a numbered table row — "3<TAB>q02<TAB>partially_correct<TAB>because ...".
    Anything after the label is kept verbatim as that grade's reason; the
    reasons are never used to decide the label, only stored alongside it, so
    the disagreements with the judge can be read rather than guessed at.

    Refuses what it cannot map rather than guessing, validates the qids
    against the sample sheet, and reports what is missing, so a partial paste
    cannot be mistaken for a complete one.
    """
    expected = [g["qid"] for g in
                json.load(open(SAMPLE_FILE, encoding="utf-8"))["grades"]]
    grades, bad, skipped = {}, [], []
    for raw in open(path, encoding="utf-8"):
        line = raw.strip().lstrip("-*\u2022").strip()
        if not line or line.startswith("#"):
            continue
        m = QID.search(line)
        if not m or not INDEX.fullmatch(line[:m.start()].replace("\t", " ")):
            skipped.append(raw.rstrip())   # prose, a header row, a stray line
            continue
        label, reason = split_label(line[m.end():])
        if label is None:
            bad.append(raw.rstrip())       # a grade line we could not read
            continue
        qid = m.group(1).lower()
        if qid in grades and grades[qid]["grade"] != label:
            raise SystemExit(f"{qid} graded twice, differently: "
                             f"{grades[qid]['grade']} then {label}")
        grades.setdefault(qid, {"grade": label, "reason": reason})

    unknown = sorted(set(grades) - set(expected))
    missing = [q for q in expected if q not in grades]
    for line in bad:
        print(f"  could not parse: {line!r}")
    for line in skipped:
        print(f"  ignored (no question id): {line[:70]!r}")
    if unknown:
        print(f"  not in the sample sheet: {unknown}")
    withreason = sum(1 for g in grades.values() if g["reason"])
    print(f"parsed {len(grades)} of {len(expected)} sampled questions, "
          f"{withreason} with a reason")
    if missing:
        print(f"still ungraded ({len(missing)}): {' '.join(missing)}")
    json.dump({"grades": [{"qid": q, **grades[q]} for q in expected
                          if q in grades]},
              open(HAND_FILE, "w"), indent=1)
    print(f"written to {HAND_FILE}")
    return len(grades), len(expected)


def kappa(a, b):
    """Cohen's kappa for two raters over the same items."""
    cats = sorted(set(a) | set(b))
    n = len(a)
    po = sum(x == y for x, y in zip(a, b)) / n
    pe = sum((a.count(c) / n) * (b.count(c) / n) for c in cats)
    return po, (po - pe) / (1 - pe) if pe != 1 else float("nan")


def cmd_agreement(path=JUDGE_FILE):
    if not os.path.exists(HAND_FILE):
        raise SystemExit(f"{HAND_FILE} not found — hand grades go there, as "
                         f'{{"grades": [{{"qid": "q01", "grade": "correct"}}, …]}}')
    hand_rec = {g["qid"]: g for g in
                json.load(open(HAND_FILE, encoding="utf-8"))["grades"]}
    hand = {q: g["grade"] for q, g in hand_rec.items()}
    judged = {g["qid"]: g for g in
              json.load(open(path, encoding="utf-8"))["grades"]}
    print(f"judge grades: {path}")
    pairs = [(q, hand[q], judged[q]["label"]) for q in sorted(hand)
             if q in judged and judged[q]["label"] is not None]
    missing = sorted(set(hand) - {q for q, _, _ in pairs})
    if missing:
        print(f"no usable judge grade for: {missing}")
    expected = [g["qid"] for g in
                json.load(open(SAMPLE_FILE, encoding="utf-8"))["grades"]]
    if len(pairs) < len(expected):
        print(f"\n*** PARTIAL: {len(pairs)} of {len(expected)} sampled "
              f"questions are graded. The figures below are a check that the "
              f"harness runs, not the measurement. Cohen's kappa on a handful "
              f"of items is noise. ***")
    h = [x for _, x, _ in pairs]
    j = [y for _, _, y in pairs]
    po, k = kappa(h, j)
    print(f"\nitems compared: {len(pairs)}")
    print(f"raw agreement:  {po:.3f}  ({sum(x == y for x, y in zip(h, j))}"
          f"/{len(pairs)})")
    print(f"Cohen's kappa:  {k:.3f}")
    print("\nper item (hand -> judge):")
    for q, x, y in pairs:
        mark = "ok " if x == y else "DIFF"
        print(f"  {mark} {q:4} {x:18} -> {y:18} {judged[q]['reason'][:60]}")
        if x != y:
            # both sides' reasoning, for reading the disagreement rather than
            # guessing at it
            if hand_rec[q].get("reason"):
                print(f"         hand:  {hand_rec[q]['reason']}")
            print(f"         judge: {judged[q]['reason']}")
    print("\nconfusion (rows = hand, cols = judge):")
    cats = sorted(set(h) | set(j))
    print("            " + "".join(f"{c[:9]:>11}" for c in cats))
    for r in cats:
        row = "".join(f"{sum(1 for x, y in zip(h, j) if x == r and y == c):>11}"
                      for c in cats)
        print(f"  {r[:10]:10}{row}")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--sample", nargs="?", const=15, type=int,
                   help="pick or extend the sample to this size")
    p.add_argument("--run", action="store_true")
    p.add_argument("--run2", action="store_true",
                   help="the two-call judge, over the hand-graded sample")
    p.add_argument("--agreement", nargs="?", const=JUDGE_FILE,
                   metavar="JUDGE_FILE",
                   help=f"compare a judge run against {HAND_FILE} "
                        f"(default {JUDGE_FILE})")
    p.add_argument("--ingest", metavar="FILE",
                   help="read pasted hand grades into "
                        + HAND_FILE)
    p.add_argument("--model", default=None, help="override the judge model")
    a = p.parse_args()
    if a.model:
        pipeline.MODEL = a.model
    if a.ingest:
        cmd_ingest(a.ingest)
    elif a.sample:
        cmd_sample(a.sample)
    elif a.run:
        cmd_run()
    elif a.run2:
        cmd_run2()
    elif a.agreement:
        cmd_agreement(a.agreement)
    else:
        p.error("give --sample, --run, --run2, --ingest or --agreement")
