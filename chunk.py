"""
Split crawled pages into overlapping chunks for retrieval.

Usage:
    python chunk.py

Input:
    data/pages.jsonl    {url, title, text, n_chars} per page
    data/faqs.jsonl     {faq_id, question, answer, url, ...} per FAQ pair (optional)
Output:
    data/chunks.jsonl   {chunk_id, url, title, text, position, n_chars, source}

Crawled pages go through the chunker. FAQ pairs do not: each pair becomes
exactly one chunk, question and answer together. They average ~300 chars and
are already self-contained units of meaning — splitting or merging them would
destroy the one property that makes them worth more than prose. The question
is kept in the chunk text because a user's query matches the question, not
the answer.

This is a v1 meant to be measured, not admired. The parameters at the top
are the whole design; everything else is bookkeeping.
"""

import json
import os
import re
import statistics

PAGES_FILE = os.path.join("data", "pages.jsonl")
FAQS_FILE = os.path.join("data", "faqs.jsonl")
CHUNKS_FILE = os.path.join("data", "chunks.jsonl")

TARGET = 800      # aim for chunks this big, in characters
OVERLAP = 150     # carry this much of the previous chunk into the next one
MIN_CHARS = 100   # anything smaller gets merged backwards instead of emitted

# An atom is the smallest unit we will never split across chunks. Capping it
# at TARGET - OVERLAP guarantees any atom fits in a fresh chunk that already
# carries its overlap, which keeps the packing loop simple.
MAX_ATOM = TARGET - OVERLAP

PARAGRAPH_BREAK = re.compile(r"\n\s*\n")
SENTENCE_END = re.compile(r"(?<=[.!?।])\s+")


# --- 1. Breaking text into atoms ---------------------------------------------
# Preference order: paragraph > sentence > hard cut at a space. The hard cut
# is last because it's the only one that can land mid-thought.

def hard_cut(text):
    """Split over-long text at whitespace, never inside a word."""
    words, pieces, current = text.split(), [], ""
    for word in words:
        candidate = f"{current} {word}".strip()
        if current and len(candidate) > MAX_ATOM:
            pieces.append(current)
            current = word
        else:
            current = candidate
    if current:
        pieces.append(current)
    return pieces


def to_atoms(text):
    """Return the page as a list of pieces, each at most MAX_ATOM chars."""
    atoms = []
    for paragraph in PARAGRAPH_BREAK.split(text):
        paragraph = paragraph.strip()
        if not paragraph:
            continue
        if len(paragraph) <= MAX_ATOM:
            atoms.append(paragraph)
            continue

        # too long to keep whole — try sentences
        for sentence in SENTENCE_END.split(paragraph):
            sentence = sentence.strip()
            if not sentence:
                continue
            if len(sentence) <= MAX_ATOM:
                atoms.append(sentence)
            else:
                atoms.extend(hard_cut(sentence))
    return atoms


# --- 2. Packing atoms into chunks --------------------------------------------

def tail_for_overlap(text):
    """The last ~OVERLAP chars of a chunk, trimmed to start at a word."""
    if len(text) <= OVERLAP:
        return text
    tail = text[-OVERLAP:]
    space = tail.find(" ")
    return tail[space + 1:] if space != -1 else tail


def chunk_text(text):
    """Return the page text as a list of overlapping chunk strings."""
    atoms = to_atoms(text)
    if not atoms:
        return []

    chunks, current = [], ""
    for atom in atoms:
        candidate = f"{current}\n\n{atom}" if current else atom
        if current and len(candidate) > TARGET:
            chunks.append(current)
            overlap = tail_for_overlap(current)
            current = f"{overlap}\n\n{atom}"
        else:
            current = candidate
    if current:
        chunks.append(current)

    # A final chunk can come out tiny — fold it back rather than emit a stub.
    # (Merging wins over the size target: a merged chunk may exceed TARGET.)
    merged = []
    for chunk in chunks:
        if merged and len(chunk) < MIN_CHARS:
            merged[-1] = f"{merged[-1]}\n\n{chunk}"
        else:
            merged.append(chunk)
    return merged


# --- 3. Identifiers ----------------------------------------------------------

def slug_for(url, seen):
    """A readable, stable, unique id stem from the URL path."""
    path = re.sub(r"^https?://[^/]+/?", "", url).strip("/")
    slug = re.sub(r"[^a-z0-9]+", "-", path.lower()).strip("-") or "home"
    if slug in seen:                       # different URLs, same slug
        seen[slug] += 1
        slug = f"{slug}-{seen[slug]}"
    else:
        seen[slug] = 1
    return slug


# --- 4. FAQ pairs: one chunk each, no chunking -------------------------------

def faq_chunks():
    """One chunk per Q&A pair. Returns [] if faq_extract.py hasn't been run."""
    if not os.path.exists(FAQS_FILE):
        return []

    records = []
    with open(FAQS_FILE, encoding="utf-8") as f:
        for position, line in enumerate(f):
            faq = json.loads(line)
            text = f"Q: {faq['question']}\nA: {faq['answer']}"
            records.append({
                # keyed by the payload's own id, so the id survives the bank
                # inserting a question in the middle of the list
                "chunk_id": f"faqs#{faq['faq_id']}",
                "url": faq["url"],
                "title": f"FAQ: {faq.get('category', '')}".strip(" :"),
                "text": text,
                "position": position,
                "n_chars": len(text),
                "source": "faq",
            })
    return records


# --- 5. Run ------------------------------------------------------------------

def build():
    pages = [json.loads(line) for line in open(PAGES_FILE, encoding="utf-8")]

    records, seen, empty = [], {}, []
    for page in pages:
        slug = slug_for(page["url"], seen)
        texts = chunk_text(page["text"])
        if not texts:
            empty.append(page["url"])
        for position, text in enumerate(texts):
            records.append({
                "chunk_id": f"{slug}#{position}",
                "url": page["url"],
                "title": page["title"],
                "text": text,
                "position": position,
                "n_chars": len(text),
                "source": "page",
            })

    records.extend(faq_chunks())

    with open(CHUNKS_FILE, "w", encoding="utf-8") as f:
        for record in records:
            f.write(json.dumps(record, ensure_ascii=False) + "\n")

    return pages, records, empty


def summarise(pages, records, empty):
    page_chunks = [r for r in records if r["source"] == "page"]
    faqs = [r for r in records if r["source"] == "faq"]

    per_page = {}
    for record in page_chunks:
        per_page[record["url"]] = per_page.get(record["url"], 0) + 1
    counts = sorted(per_page.values())
    sizes = sorted(r["n_chars"] for r in page_chunks)

    def line(label, values):
        print(f"  {label:16} min {min(values)} / median "
              f"{statistics.median(values):.0f} / max {max(values)}")

    print(f"\nwrote {CHUNKS_FILE}")
    print(f"\n{len(records)} chunks total "
          f"({sum(r['n_chars'] for r in records):,} chars)")
    print(f"  {len(page_chunks):>4} from {len(pages)} crawled pages "
          f"({sum(sizes):,} chars)")
    print(f"  {len(faqs):>4} from FAQ pairs, one chunk each "
          f"({sum(r['n_chars'] for r in faqs):,} chars)")

    print("\ncrawled pages:")
    line("chunks per page", counts)
    line("chunk size", sizes)
    if faqs:
        faq_sizes = sorted(r["n_chars"] for r in faqs)
        print("FAQ pairs (unchunked):")
        line("chunk size", faq_sizes)
    if empty:
        print(f"  {len(empty)} page(s) produced no chunks: {empty}")
    over = [r for r in page_chunks if r["n_chars"] > TARGET]
    print(f"\n  {len(over)} page chunk(s) over the {TARGET}-char target "
          f"(short tails merged backwards). FAQ pairs are exempt: they are "
          f"kept whole by design.")

    by_size = sorted(page_chunks, key=lambda r: r["n_chars"])
    for label, group in (("shortest", by_size[:3]), ("longest", by_size[-3:])):
        print(f"\n3 {label}:")
        for r in group:
            preview = " ".join(r["text"].split())[:80]
            print(f"  {r['n_chars']:>5}  {r['url']}\n         {preview}")

    print("\n--- 2 sample chunks from the middle of the distribution ---")
    middle = len(by_size) // 2
    for r in by_size[middle:middle + 2]:
        print(f"\n[{r['chunk_id']}]  {r['n_chars']} chars  position {r['position']}")
        print(f"{r['url']}")
        print(f"title: {r['title']}")
        print("-" * 70)
        print(r["text"])
        print("-" * 70)


if __name__ == "__main__":
    summarise(*build())
