"""
Search the chunk index from the command line.

Usage:
    python search.py "what is the minimum age for a credit card"
    python search.py -k 10 "documents required for a home loan"

Brute-force: one dot product against all 748 vectors. Both sides are
L2-normalised, so the score IS cosine similarity, in [-1, 1].

Four retrieval modes, selected with --mode or RETRIEVAL_MODE. "dense" is the
default and the only one that has passed its pre-registered test:

    dense     cosine over the whole index
    hybrid    BM25 fused with dense by RRF, k=60   (rejected in Phase 7c)
    rerank_a  dense top-40 -> cross-encoder -> top k
    rerank_b  dense top-20 + BM25 top-20, deduped -> cross-encoder -> top k

All of them score the same string per chunk, `text_for_embedding` (title plus
chunk text), so the three stages cannot drift apart.
"""

import argparse
import json
import math
import os
import re
import sys

import numpy as np

from embed import META_FILE, VECTORS_FILE, load_model, text_for_embedding

PREVIEW_CHARS = 200

# "hybrid" fuses BM25 with the dense ranking; "dense" is the original
# behaviour, kept so the two can be measured against each other.
# Default is "rerank_b", adopted in Phase 7d: recall@5 45/46 against dense's
# 44/46, MRR@5 0.830 against 0.808, at ~719ms per query against ~9ms. It is
# also the only mode that retrieves the SWIFT chunk. One known regression
# came with it — q41, below.
#
# "hybrid" FAILED its pre-registered test: it lost three questions at recall@5
# (44 -> 41 of 46), tripping the stopping rule, and did not fix the SWIFT
# query it was built for. The rejected code stays, because the result is worth
# keeping and recall@1 genuinely improved.
#
#   dense     cosine over the whole index
#   hybrid    BM25 fused with dense by RRF (rejected, Phase 7c)
#   rerank_a  dense top-40 -> cross-encoder -> top k
#   rerank_b  dense top-20 + BM25 top-20, deduped -> cross-encoder -> top k
#
# Set RETRIEVAL_MODE to reproduce any of them. See the README.
MODES = ("dense", "hybrid", "rerank_a", "rerank_b")
RETRIEVAL_MODE = os.environ.get("RETRIEVAL_MODE", "rerank_b")

RERANK_MODEL = "cross-encoder/ms-marco-MiniLM-L-6-v2"
RERANK_DEPTH_A = 40        # dense candidates fed to the reranker in mode A
RERANK_DEPTH_B = 20        # per arm in mode B, so up to 40 unique candidates

RRF_K = 60            # the standard default. Deliberately not tuned: a
                      # smaller k rewards lexical rank 1 much more, which
                      # would make the SWIFT query pass by construction.
BM25_K1, BM25_B = 1.5, 0.75      # also standard defaults, also not tuned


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


def tokenize(text):
    """lowercase, split on anything not a letter or digit, no stemming."""
    return [t for t in re.split(r"[^a-z0-9]+", text.lower()) if t]


class BM25:
    """Okapi BM25 over the chunk texts, scored with numpy over postings.

    Indexes the same string that gets embedded — `text_for_embedding`, i.e.
    title plus chunk — so the lexical and dense sides see the same document.
    If that function changes, both change together.
    """

    def __init__(self, docs):
        self.n = len(docs)
        self.lengths = np.array([len(d) for d in docs], dtype=np.float32)
        self.avg_length = float(self.lengths.mean()) if self.n else 0.0

        counts, postings = [], {}
        for i, doc in enumerate(docs):
            c = {}
            for term in doc:
                c[term] = c.get(term, 0) + 1
            counts.append(c)
            for term, freq in c.items():
                rows, freqs = postings.setdefault(term, ([], []))
                rows.append(i)
                freqs.append(freq)
        self.postings = {t: (np.array(r), np.array(f, dtype=np.float32))
                         for t, (r, f) in postings.items()}
        self.idf = {t: math.log(1 + (self.n - len(r) + 0.5) / (len(r) + 0.5))
                    for t, (r, _) in self.postings.items()}
        # the length-normalisation denominator term, precomputed per document
        self._norm = BM25_K1 * (1 - BM25_B
                                + BM25_B * self.lengths / self.avg_length)

    def scores(self, question):
        out = np.zeros(self.n, dtype=np.float32)
        for term in set(tokenize(question)):
            hit = self.postings.get(term)
            if hit is None:
                continue
            rows, freqs = hit
            out[rows] += self.idf[term] * (freqs * (BM25_K1 + 1)) / (
                freqs + self._norm[rows])
        return out


_BM25_CACHE = {}


def bm25_index(meta):
    """Built once per index and cached, so a server pays for it at startup."""
    key = id(meta)
    if key not in _BM25_CACHE:
        _BM25_CACHE[key] = BM25([tokenize(text_for_embedding(m)) for m in meta])
    return _BM25_CACHE[key]


def ranks_of(scores):
    """1-based ranks, highest score first, with ties sharing the best rank.

    Ties matter here: most documents score exactly 0 on a short query, and
    breaking those ties by array position would hand an arbitrary advantage
    to whatever happens to sit earlier in the index.
    """
    order = np.argsort(-scores, kind="stable")
    ordered = scores[order]
    positions = np.arange(1, len(scores) + 1)
    starts_group = np.r_[True, ordered[1:] != ordered[:-1]]
    group_rank = np.maximum.accumulate(np.where(starts_group, positions, 0))
    ranks = np.empty(len(scores), dtype=np.int64)
    ranks[order] = group_rank
    return ranks


def rrf(*score_lists, k=RRF_K):
    """Reciprocal rank fusion: sum of 1/(k + rank) over the input rankings.

    Rank-based, so the two scales — cosine in [-1, 1] and unbounded BM25 —
    never have to be reconciled or weighted.
    """
    fused = np.zeros(len(score_lists[0]), dtype=np.float64)
    for scores in score_lists:
        fused += 1.0 / (k + ranks_of(scores))
    return fused


_RERANKER = []


def reranker():
    """The cross-encoder, loaded once.

    CPU for the same reason the embedder is: a 7B model in Ollama owns the GPU
    on this 8 GB machine, and a second model on MPS alongside it raises
    torch.OutOfMemoryError. A 6-layer cross-encoder is small enough that the
    CPU is merely slow, not unusable.
    """
    if not _RERANKER:
        from sentence_transformers import CrossEncoder
        _RERANKER.append(CrossEncoder(RERANK_MODEL, device="cpu"))
    return _RERANKER[0]


def rerank(question, rows, meta):
    """Order candidate rows by cross-encoder relevance, best first.

    Scores (question, title + chunk) pairs — `text_for_embedding`, the same
    string the dense index and BM25 both use — so all three stages see one
    document and none of them can drift from the others.

    Unlike rank fusion this reads the pair together, which is the whole point:
    fusion could not tell that a page mentioning SWIFT in its payment
    instructions is not the page that states the bank's SWIFT code.
    """
    pairs = [(question, text_for_embedding(meta[i])) for i in rows]
    scores = reranker().predict(pairs)
    return [rows[j] for j in np.argsort(-np.asarray(scores))]


def search(question, vectors, meta, model, k=5, mode=None):
    """Top k as (cosine, chunk) pairs.

    The returned score is always the dense cosine, in hybrid mode too. The
    fused score is a rank-fusion number with no meaning outside this call,
    and every caller that reports a score — the eval's distributions, the
    answer pipeline's best_score — means cosine by it. In hybrid mode the
    ordering changes and the reported score does not, so a chunk retrieved
    lexically shows its real, low cosine. That is a feature: it is how the
    SWIFT chunk's 0.4481 stays visible.
    """
    mode = mode or RETRIEVAL_MODE
    query = model.encode([question], convert_to_numpy=True,
                         normalize_embeddings=True)[0]
    dense = vectors @ query                   # cosine, because both are unit

    if mode == "dense":
        top = np.argsort(-dense)[:k]
    elif mode == "hybrid":
        top = np.argsort(-rrf(dense, bm25_index(meta).scores(question)))[:k]
    elif mode == "rerank_a":
        candidates = list(np.argsort(-dense)[:RERANK_DEPTH_A])
        top = rerank(question, candidates, meta)[:k]
    elif mode == "rerank_b":
        lexical = np.argsort(-bm25_index(meta).scores(question))
        # dict.fromkeys keeps first-seen order while de-duplicating, so a
        # chunk both arms return is scored once, not twice
        candidates = list(dict.fromkeys(
            [int(i) for i in np.argsort(-dense)[:RERANK_DEPTH_B]]
            + [int(i) for i in lexical[:RERANK_DEPTH_B]]))
        top = rerank(question, candidates, meta)[:k]
    else:
        sys.exit(f"unknown retrieval mode {mode!r} — use one of {MODES}")

    return [(float(dense[i]), meta[i]) for i in top]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("question")
    parser.add_argument("-k", type=int, default=5, help="results to show")
    parser.add_argument("--mode", choices=MODES, default=None,
                        help=f"retrieval mode (default {RETRIEVAL_MODE!r}, "
                             f"settable with RETRIEVAL_MODE)")
    args = parser.parse_args()

    vectors, meta = load_index()
    results = search(args.question, vectors, meta, load_model(), args.k,
                     mode=args.mode)

    print(f'\nQ: "{args.question}"   [{args.mode or RETRIEVAL_MODE} retrieval]\n')
    for rank, (score, m) in enumerate(results, 1):
        preview = " ".join(m["text"].split())[:PREVIEW_CHARS]
        print(f"{rank}. {score:.4f}  {m['url']}")
        print(f"   [{m['chunk_id']}] {m['title']}")
        print(f"   {preview}\n")


if __name__ == "__main__":
    main()
