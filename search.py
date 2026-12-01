"""
Search the chunk index from the command line.

Usage:
    python search.py "what is the minimum age for a credit card"
    python search.py -k 10 "documents required for a home loan"

Brute-force: one dot product against all 532 vectors. Both sides are
L2-normalised, so the score IS cosine similarity, in [-1, 1].
"""

import argparse
import json
import os
import sys

import numpy as np

from embed import META_FILE, VECTORS_FILE, load_model

PREVIEW_CHARS = 200


def load_index():
    if not os.path.exists(VECTORS_FILE):
        sys.exit(f"{VECTORS_FILE} not found — run `python embed.py` first")
    vectors = np.load(VECTORS_FILE)
    meta = [json.loads(line) for line in open(META_FILE, encoding="utf-8")]
    if len(meta) != len(vectors):
        sys.exit(f"index mismatch: {len(vectors)} vectors, {len(meta)} meta rows")
    return vectors, meta


def chunks_by_id():
    """chunk_id -> full chunk record, for rehydrating a saved run.

    answer_results.json stores only each hit's url, score and chunk_id — not
    its text, which would triple the file. Anything that needs to re-read the
    passages a run was given (the judge, the numeric check) joins back here.
    """
    return {json.loads(line)["chunk_id"]: json.loads(line)
            for line in open(META_FILE, encoding="utf-8")}


def rehydrate(retrieved, by_id=None):
    """A saved run's `retrieved` list -> the (score, meta) pairs it was given."""
    by_id = by_id if by_id is not None else chunks_by_id()
    missing = [h["chunk_id"] for h in retrieved if h["chunk_id"] not in by_id]
    if missing:
        sys.exit(f"chunk(s) {missing} are not in {META_FILE} — the index has "
                 f"been rebuilt since this run, so it cannot be re-read")
    return [(h["score"], by_id[h["chunk_id"]]) for h in retrieved]


def search(question, vectors, meta, model, k=5):
    query = model.encode([question], convert_to_numpy=True,
                         normalize_embeddings=True)[0]
    scores = vectors @ query                  # cosine, because both are unit
    top = np.argsort(-scores)[:k]
    return [(float(scores[i]), meta[i]) for i in top]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("question")
    parser.add_argument("-k", type=int, default=5, help="results to show")
    args = parser.parse_args()

    vectors, meta = load_index()
    results = search(args.question, vectors, meta, load_model(), args.k)

    print(f'\nQ: "{args.question}"\n')
    for rank, (score, m) in enumerate(results, 1):
        preview = " ".join(m["text"].split())[:PREVIEW_CHARS]
        print(f"{rank}. {score:.4f}  {m['url']}")
        print(f"   [{m['chunk_id']}] {m['title']}")
        print(f"   {preview}\n")


if __name__ == "__main__":
    main()
