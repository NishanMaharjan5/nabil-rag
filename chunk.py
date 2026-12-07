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


# --- 1a. Lists are atoms, not paragraphs -------------------------------------
# extract() emits "- item" lines with two-space indents for nesting, and the
# prose path then tore them apart: these pages have no blank lines at all, so
# PARAGRAPH_BREAK never matches, the whole page is one paragraph, and anything
# over MAX_ATOM falls through to hard_cut().
#
# Two answers were wrong because of it. The savings-account answer cited a
# chunk whose "How To Apply" list ended at "Download application form" while
# the print-and-submit sub-steps sat in the next chunk, so "follow the steps
# provided [1]" pointed at no steps. The AppleBNPL answer merged two parallel
# procedures because one chunk held the second heading and a step line from
# the first list.
#
# So a list plus the lines introducing it is one atom. The packer never splits
# an atom, so the list survives. If the list is too big to be an atom it is
# split between TOP-LEVEL items only, with the heading repeated, and a nested
# sub-list always stays with the item it belongs to.

LIST_LINE = re.compile(r"^\s*(?:-|\d+\.)\s")
TOP_LEVEL_ITEM = re.compile(r"^(?:-|\d+\.)\s")
LEAD_IN_LINES = 2       # "How To Apply", then "To open an account you ...:"
LEAD_IN_CHARS = 170


def looks_like_lead_in(line):
    """Does this line introduce the list under it, rather than end a thought?

    A colon is the strongest signal and is accepted at any length, because the
    sentence that matters most on the savings page — "you just have to follow
    either of the procedures mentioned below:" — is 99 characters and is the
    one that tells a reader the items are alternatives.
    """
    line = line.strip()
    if not line:
        return False
    return line.endswith(":") or (len(line) <= LEAD_IN_CHARS
                                  and not line.endswith((".", "!", "?")))


def group_items(lines):
    """List lines -> top-level items, each carrying its own nested lines."""
    items = []
    for line in lines:
        if TOP_LEVEL_ITEM.match(line) or not items:
            items.append([line])
        else:
            items[-1].append(line)      # indented: belongs to the item above
    return items


def list_atoms(head, items):
    """One atom if the list fits; otherwise split between top-level items.

    A single item that is itself over-size is emitted whole and over target.
    Splitting it would put a parent item in one chunk and its sub-steps in
    another, which is the bug this exists to prevent.
    """
    def joined(chosen):
        body = "\n".join("\n".join(item) for item in chosen)
        return f"{head}\n{body}" if head else body

    if len(joined(items)) <= MAX_ATOM:
        return [joined(items)]

    atoms, current = [], []
    for item in items:
        if current and len(joined(current + [item])) > MAX_ATOM:
            atoms.append(joined(current))
            current = [item]
        else:
            current.append(item)
    if current:
        atoms.append(joined(current))
    return atoms


def split_lists(text):
    """Text -> ("prose", str) and ("list", (head, items)) parts, in order.

    The lines introducing a list are moved out of the prose and into the list
    part, so they are not emitted twice and cannot be separated from it.
    """
    lines = text.split("\n")
    parts, buffer, i = [], [], 0
    while i < len(lines):
        if not LIST_LINE.match(lines[i]):
            buffer.append(lines[i])
            i += 1
            continue

        end = i
        while end < len(lines) and LIST_LINE.match(lines[end]):
            end += 1

        while buffer and not buffer[-1].strip():
            buffer.pop()                        # a blank never introduces a list
        head = []
        while (buffer and len(head) < LEAD_IN_LINES
               and looks_like_lead_in(buffer[-1])):
            head.insert(0, buffer.pop().strip())
        if any(line.strip() for line in buffer):
            parts.append(("prose", "\n".join(buffer).strip()))
        buffer = []
        parts.append(("list", ("\n".join(head), group_items(lines[i:end]))))
        i = end

    if any(line.strip() for line in buffer):
        parts.append(("prose", "\n".join(buffer).strip()))
    return parts


def to_atoms(text):
    """Return the page as a list of pieces, each at most MAX_ATOM chars —
    except a list item whose own sub-steps make it bigger."""
    atoms = []
    for kind, body in split_lists(text):
        if kind == "list":
            head, items = body
            atoms.extend(list_atoms(head, items))
        else:
            atoms.extend(prose_atoms(body))
    return atoms


def prose_atoms(text):
    """The original paragraph > sentence > hard-cut path, for non-list text."""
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


# --- 2. Overlap helper -------------------------------------------------------

def tail_for_overlap(text):
    """The last ~OVERLAP chars of a chunk, trimmed to start at a word."""
    if len(text) <= OVERLAP:
        return text
    tail = text[-OVERLAP:]
    space = tail.find(" ")
    return tail[space + 1:] if space != -1 else tail


# --- 2a. Tables are chunked differently -------------------------------------
# extract() emits one line per table row, cells joined with " | ". The
# ordinary path destroyed that: a table has no blank lines, so it is a single
# paragraph, and a paragraph over MAX_ATOM with no sentence punctuation falls
# through to hard_cut(), which does text.split() and rejoins with spaces. The
# row boundaries were deleted there, which is why Phase 7e's table work never
# reached the model.
#
# So table blocks are split only on row boundaries, and every piece repeats
# the header row and the heading above the table. A row that lands in the
# second chunk of /interest-rate still arrives under "% PER ANNUM".

MIN_TABLE_ROWS = 2    # a lone " | " line in prose is prose, not a table


def is_row(line):
    return " | " in line


def looks_like_heading(line):
    """A short line that introduces what follows, rather than a sentence."""
    line = line.strip()
    return bool(line) and len(line) <= 100 and not line.endswith((".", "!", "?"))


def segment(text):
    """The page as ("prose", str) and ("table", [rows]) blocks, in order."""
    blocks = []
    for line in text.split("\n"):
        kind = "table" if is_row(line) else "prose"
        if blocks and blocks[-1][0] == kind:
            blocks[-1][1].append(line)
        else:
            blocks.append((kind, [line]))

    # a table block shorter than MIN_TABLE_ROWS is really prose
    out = []
    for kind, lines in blocks:
        if kind == "table" and len(lines) < MIN_TABLE_ROWS:
            kind = "prose"
        if out and out[-1][0] == kind == "prose":
            out[-1][1].extend(lines)
        else:
            out.append((kind, lines))
    return [(k, "\n".join(v) if k == "prose" else v) for k, v in out]


MAX_HEADING_LINES = 3
MAX_HEADING_CHARS = 150


def heading_above(prose):
    """The trailing run of heading-ish lines above a table.

    More than one, because /interest-rate labels its tables in layers —
    "B FIXED DEPOSIT-NPR" then "Individual-Normal" then the rows. Taking only
    the last line stranded the section name in a stub chunk of its own and
    left the rows under a label that did not say which deposit class they
    were. Stops at the first line that is not heading-shaped, so prose above
    a table is never dragged in.
    """
    heads = []
    for line in reversed((prose or "").split("\n")):
        line = line.strip()
        if not line:
            if heads:
                break          # a blank line ends the run
            continue
        if not looks_like_heading(line) or len(heads) >= MAX_HEADING_LINES:
            break
        heads.append(line)
        if sum(len(h) for h in heads) > MAX_HEADING_CHARS:
            break
    return list(reversed(heads))


def table_chunks(rows, heads):
    """Split a table on row boundaries only. Never hard_cut inside a table.

    Each piece carries the headings and the header row, so no chunk contains
    rows whose columns it cannot name. A single row longer than TARGET is
    emitted whole and over target: cutting it would put a product in one
    chunk and its rate in another, which is the error this is here to stop.
    """
    header = rows[0]
    prefix = [line for line in list(heads) + [header] if line]
    body = rows[1:] if len(rows) > 1 else rows

    chunks, current = [], []
    for row in body:
        trial = prefix + current + [row]
        if current and len("\n".join(trial)) > TARGET:
            chunks.append("\n".join(prefix + current))
            current = [row]
        else:
            current.append(row)
    if current:
        chunks.append("\n".join(prefix + current))
    return chunks


# --- 2b. Packing atoms into chunks ------------------------------------------

def prose_chunks(text):
    """The original path, unchanged, for everything that is not a table."""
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
    return chunks


def chunk_text(text):
    """Return the page text as a list of chunk strings.

    Prose and tables are chunked separately and a table is a hard boundary,
    so no chunk is half prose and half table. A page with no " | " lines goes
    through exactly the path it did before.
    """
    blocks = segment(text)
    pieces = []           # (kind, text)
    for i, (kind, body) in enumerate(blocks):
        if kind == "prose":
            pieces += [("prose", c) for c in prose_chunks(body)]
        else:
            previous = blocks[i - 1][1] if i and blocks[i - 1][0] == "prose" else ""
            heads = heading_above(previous)
            # The headings are about to be copied into every chunk of this
            # table. If the prose chunk just before it contains nothing else,
            # it is pure duplication — a 19-character stub like "365 Days
            # Counter ##" that can never be retrieved usefully. Drop it.
            if heads and pieces and pieces[-1][0] == "prose":
                leftover = [ln.strip() for ln in pieces[-1][1].split("\n")
                            if ln.strip() and ln.strip() not in heads]
                if not leftover:
                    pieces.pop()
            pieces += [("table", c) for c in table_chunks(body, heads)]

    # A final chunk can come out tiny — fold it back rather than emit a stub.
    # (Merging wins over the size target: a merged chunk may exceed TARGET.)
    # Kinds are never merged across: folding a prose stub into a table chunk
    # would append rows-less text under a header row.
    merged = []
    for kind, chunk in pieces:
        if merged and merged[-1][0] == kind and len(chunk) < MIN_CHARS:
            merged[-1] = (kind, f"{merged[-1][1]}\n\n{chunk}")
        else:
            merged.append((kind, chunk))
    return [chunk for _, chunk in merged]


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
