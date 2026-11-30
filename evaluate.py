"""
Measure retrieval against the frozen evaluation set.

Usage:
    python evaluate.py

Input:
    data/eval_set.jsonl   50 questions; expected_url is a list of acceptable URLs
    data/embeddings.npy + data/chunk_meta.jsonl
Output:
    data/eval_results.json   per-question detail, for comparing runs later

A question counts as a hit at k if ANY acceptable URL appears in the top k
retrieved chunks. Questions with an empty expected_url are unanswerable and
are excluded from every metric — they are reported as a score distribution
instead, because turning them into a metric requires choosing a threshold,
and that choice should be made after looking at the numbers, not before.
"""

import json
import os
import statistics

from embed import load_model
from search import load_index, search

EVAL_FILE = os.path.join("data", "eval_set.jsonl")
RESULTS_FILE = os.path.join("data", "eval_results.json")
K = 5
CATEGORIES = ("fees", "documents", "features", "eligibility", "process")


def recall_at(results, k):
    """Did an acceptable URL appear in the top k?"""
    return any(m["url"] in results["acceptable"] for _, m in results["hits"][:k])


def first_hit_rank(results, k):
    for rank, (_, m) in enumerate(results["hits"][:k], 1):
        if m["url"] in results["acceptable"]:
            return rank
    return None


def main():
    questions = [json.loads(l) for l in open(EVAL_FILE, encoding="utf-8")]
    vectors, meta = load_index()
    model = load_model()
    print(f"{len(questions)} questions | {len(vectors)} chunks indexed\n")

    rows = []
    for q in questions:
        hits = search(q["question"], vectors, meta, model, k=K)
        row = {"qid": q["qid"], "question": q["question"],
               "category": q["category"], "acceptable": set(q["expected_url"]),
               "answerable": bool(q["expected_url"]), "hits": hits,
               "best_score": hits[0][0]}
        row["rank"] = first_hit_rank(row, K)
        rows.append(row)

    answerable = [r for r in rows if r["answerable"]]
    unanswerable = [r for r in rows if not r["answerable"]]

    def metrics(group):
        n = len(group)
        if not n:
            return None
        return {
            "n": n,
            "recall@1": sum(1 for r in group if recall_at(r, 1)) / n,
            "recall@3": sum(1 for r in group if recall_at(r, 3)) / n,
            "recall@5": sum(1 for r in group if recall_at(r, 5)) / n,
            "mrr@5": sum(1 / r["rank"] if r["rank"] else 0 for r in group) / n,
        }

    overall = metrics(answerable)
    print("=" * 66)
    print(f"OVERALL — {overall['n']} answerable questions")
    print("=" * 66)
    for key in ("recall@1", "recall@3", "recall@5", "mrr@5"):
        print(f"  {key:10} {overall[key]:.3f}")

    print("\n" + "=" * 66)
    print("BY CATEGORY")
    print("=" * 66)
    print(f"{'category':12} {'n':>3} {'R@1':>6} {'R@3':>6} {'R@5':>6} {'MRR@5':>7}")
    by_cat = {}
    for cat in CATEGORIES:
        group = [r for r in answerable if r["category"] == cat]
        m = metrics(group)
        if not m:
            continue
        by_cat[cat] = m
        print(f"{cat:12} {m['n']:>3} {m['recall@1']:>6.2f} {m['recall@3']:>6.2f} "
              f"{m['recall@5']:>6.2f} {m['mrr@5']:>7.3f}")

    print("\n" + "=" * 66)
    print("BEST-MATCH SCORE DISTRIBUTIONS (no threshold chosen)")
    print("=" * 66)
    dists = {}
    for label, group in (("answerable", answerable), ("unanswerable", unanswerable)):
        scores = sorted(r["best_score"] for r in group)
        dists[label] = {"n": len(scores), "min": scores[0],
                        "median": statistics.median(scores), "max": scores[-1]}
        d = dists[label]
        print(f"  {label:13} n={d['n']:>2}  min {d['min']:.4f} / "
              f"median {d['median']:.4f} / max {d['max']:.4f}")

    print("\n" + "=" * 66)
    print("WHERE THE HITS CAME FROM (first matching chunk, top-5)")
    print("=" * 66)
    sources = {"faq": 0, "page": 0}
    for r in answerable:
        if r["rank"]:
            sources[r["hits"][r["rank"] - 1][1].get("source", "page")] += 1
    print(f"  faq chunks  {sources['faq']}")
    print(f"  page chunks {sources['page']}")

    failures = [r for r in answerable if not r["rank"]]
    print("\n" + "=" * 66)
    print(f"FAILURES AT RECALL@{K} — {len(failures)} of {len(answerable)}")
    print("=" * 66)
    for r in failures:
        print(f"\n{r['qid']} [{r['category']}]  {r['question']}")
        print(f"   wanted: {sorted(u.replace('https://www.nabilbank.com', '') for u in r['acceptable'])}")
        print(f"   got instead:")
        for score, m in r["hits"]:
            short = m["url"].replace("https://www.nabilbank.com", "")
            text = " ".join(m["text"].split())[:72]
            print(f"     {score:.4f} [{m.get('source', '?'):4}] {short}")
            print(f"              {text}")

    json.dump({
        "overall": overall, "by_category": by_cat, "distributions": dists,
        "hit_sources": sources,
        "questions": [{"qid": r["qid"], "question": r["question"],
                       "category": r["category"], "answerable": r["answerable"],
                       "acceptable": sorted(r["acceptable"]),
                       "rank": r["rank"], "best_score": r["best_score"],
                       "retrieved": [{"score": s, "url": m["url"],
                                      "chunk_id": m["chunk_id"],
                                      "source": m.get("source")}
                                     for s, m in r["hits"]]} for r in rows],
    }, open(RESULTS_FILE, "w"), indent=1)
    print(f"\nper-question detail written to {RESULTS_FILE}")


if __name__ == "__main__":
    main()
