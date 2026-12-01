"""
LLM-as-judge for answer correctness, plus agreement against hand grades.

Usage:
    python judge.py --sample          pick the hand-grading sample, write a blank sheet
    python judge.py --run             run the judge over every answered question
    python judge.py --agreement       compare the judge against data/hand_grades.json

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


def cmd_sample(n=15):
    """Pick the hand-grading sample: spread across categories, forced inclusions.

    Deterministic — no RNG — so the sheet can be regenerated and the choice
    audited. q38 and the fee questions are required by the grading plan
    because that is where the flattened rate tables are expected to show.
    """
    _, answered = load_run()
    by_qid = {r["qid"]: r for r in answered}
    forced = ["q38"] + [r["qid"] for r in answered if r["category"] == "fees"]
    picked = []
    for qid in forced:
        if qid in by_qid and qid not in picked:
            picked.append(qid)
    # then round-robin the remaining categories so no category is unrepresented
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

    sheet = [{"qid": q, "category": by_qid[q]["category"],
              "question": by_qid[q]["question"],
              "answer": by_qid[q]["answer"],
              "sources": [h["url"] for h in by_qid[q]["retrieved"]],
              "grade": None} for q in picked]
    json.dump({"labels": list(LABELS), "grades": sheet},
              open(SAMPLE_FILE, "w"), indent=1)
    print(f"{len(sheet)} questions written to {SAMPLE_FILE}")
    for row in sheet:
        print(f"  {row['qid']} [{row['category']}]")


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


def kappa(a, b):
    """Cohen's kappa for two raters over the same items."""
    cats = sorted(set(a) | set(b))
    n = len(a)
    po = sum(x == y for x, y in zip(a, b)) / n
    pe = sum((a.count(c) / n) * (b.count(c) / n) for c in cats)
    return po, (po - pe) / (1 - pe) if pe != 1 else float("nan")


def cmd_agreement():
    if not os.path.exists(HAND_FILE):
        raise SystemExit(f"{HAND_FILE} not found — hand grades go there, as "
                         f'{{"grades": [{{"qid": "q01", "grade": "correct"}}, …]}}')
    hand = {g["qid"]: g["grade"] for g in
            json.load(open(HAND_FILE, encoding="utf-8"))["grades"]}
    judged = {g["qid"]: g for g in
              json.load(open(JUDGE_FILE, encoding="utf-8"))["grades"]}
    pairs = [(q, hand[q], judged[q]["label"]) for q in sorted(hand)
             if q in judged and judged[q]["label"] is not None]
    missing = sorted(set(hand) - {q for q, _, _ in pairs})
    if missing:
        print(f"no usable judge grade for: {missing}")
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
    print("\nconfusion (rows = hand, cols = judge):")
    cats = sorted(set(h) | set(j))
    print("            " + "".join(f"{c[:9]:>11}" for c in cats))
    for r in cats:
        row = "".join(f"{sum(1 for x, y in zip(h, j) if x == r and y == c):>11}"
                      for c in cats)
        print(f"  {r[:10]:10}{row}")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--sample", action="store_true")
    p.add_argument("--run", action="store_true")
    p.add_argument("--agreement", action="store_true")
    p.add_argument("--model", default=None, help="override the judge model")
    a = p.parse_args()
    if a.model:
        pipeline.MODEL = a.model
    if a.sample:
        cmd_sample()
    elif a.run:
        cmd_run()
    elif a.agreement:
        cmd_agreement()
    else:
        p.error("give --sample, --run or --agreement")
