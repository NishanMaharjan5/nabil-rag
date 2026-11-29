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
