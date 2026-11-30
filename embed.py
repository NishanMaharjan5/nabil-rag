"""
Embed every chunk and save the vectors to disk.

Usage:
    python embed.py

Input:
    data/chunks.jsonl
Output:
    data/embeddings.npy     float32, shape (n_chunks, dim), L2-normalised
    data/chunk_meta.jsonl   one record per row, in the same order as the array

No vector database on purpose. At this size the whole index is a numpy
array and similarity is a dot product, so there is nothing hidden between
the question and the ranking. Revisit when the corpus is 100x bigger.
"""

import json
import os
import time

import numpy as np
from sentence_transformers import SentenceTransformer

MODEL_NAME = "all-MiniLM-L6-v2"   # 384-dim, small and fast; the v1 baseline
BATCH_SIZE = 64

CHUNKS_FILE = os.path.join("data", "chunks.jsonl")
VECTORS_FILE = os.path.join("data", "embeddings.npy")
META_FILE = os.path.join("data", "chunk_meta.jsonl")

META_FIELDS = ("chunk_id", "url", "title", "text", "source")

# Experiment (Phase 6c): the chunk's title is prepended before embedding, so
# the vector carries what the chunk is *about* — fee tables, in particular,
# are near-identical across products and never name the product themselves.
# The STORED text stays unprefixed: this changes the vector, not the citation.
PREPEND_TITLE = True


def load_model(device=None):
    """The one place the model is named, so search.py can't drift from it.

    `device` ("cpu"/"mps") or the EMBED_DEVICE env var forces placement. Needed
    because a local 7B model in Ollama occupies the GPU: on an 8 GB machine
    loading this alongside it raises torch.OutOfMemoryError. Default stays
    None, i.e. whatever sentence-transformers picks, so the embedding runs
    behind the committed index are unchanged.
    """
    device = device or os.environ.get("EMBED_DEVICE") or None
    return SentenceTransformer(MODEL_NAME, device=device)


def text_for_embedding(chunk):
    """What the model sees. Not what we store, show or cite."""
    if not PREPEND_TITLE:
        return chunk["text"]
    title = (chunk.get("title") or "").strip()
    if chunk.get("source") == "faq" and title.upper().startswith("FAQ:"):
        title = title[4:].strip()          # the category name alone
    return f"{title}\n\n{chunk['text']}" if title else chunk["text"]


def human(n_bytes):
    return f"{n_bytes / 1024 / 1024:.1f} MB"


def main():
    chunks = [json.loads(line) for line in open(CHUNKS_FILE, encoding="utf-8")]
    print(f"{len(chunks)} chunks to embed")

    t0 = time.perf_counter()
    model = load_model()
    load_seconds = time.perf_counter() - t0
    print(f"loaded {MODEL_NAME} in {load_seconds:.1f}s")
    print(f"title prepended before embedding: {PREPEND_TITLE} "
          f"(stored text is unaffected)")

    t0 = time.perf_counter()
    vectors = model.encode(
        [text_for_embedding(c) for c in chunks],
        batch_size=BATCH_SIZE,
        convert_to_numpy=True,
        normalize_embeddings=True,   # cosine similarity becomes a dot product
        show_progress_bar=True,
    ).astype(np.float32)
    embed_seconds = time.perf_counter() - t0

    # Order is the contract between these two files: row i is meta line i.
    np.save(VECTORS_FILE, vectors)
    with open(META_FILE, "w", encoding="utf-8") as f:
        for c in chunks:
            f.write(json.dumps({k: c[k] for k in META_FIELDS},
                               ensure_ascii=False) + "\n")

    norms = np.linalg.norm(vectors, axis=1)
    print(f"\nembedded   {len(chunks)} chunks")
    print(f"model      {MODEL_NAME}")
    print(f"dimension  {vectors.shape[1]}")
    print(f"shape      {vectors.shape}  dtype {vectors.dtype}")
    print(f"norms      min {norms.min():.6f} / max {norms.max():.6f} "
          f"(1.0 means normalised)")
    print(f"time       {embed_seconds:.1f}s "
          f"({len(chunks) / embed_seconds:.0f} chunks/sec), "
          f"plus {load_seconds:.1f}s to load the model")
    print(f"\n{VECTORS_FILE}   {human(os.path.getsize(VECTORS_FILE))}")
    print(f"{META_FILE}  {human(os.path.getsize(META_FILE))}")


if __name__ == "__main__":
    main()
