# Nabil Bank RAG

A retrieval system over Nabil Bank's public website. Ask a banking
question, get an answer grounded in their own pages, with a link to
the source.

Built to learn retrieval and evaluation properly — the goal is not a
working chatbot but a measured one.

## Status

- [x] Phase 1 — gather (corpus incomplete; see notes)
- [x] Phase 2 — chunk
- [x] Phase 3 — embed and index
- [ ] Phase 4 — retrieve
- [ ] Phase 5 — generate
- [ ] Phase 6 — evaluate
- [ ] Phase 7 — ship

## Setup

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python crawl.py sitemap.xml
python chunk.py
python embed.py
python search.py "documents required for a home loan"
```

In VS Code, point the Python extension at `./venv/bin/python`
(`.vscode/settings.json` does this; Cmd+Shift+P → "Python: Select
Interpreter" if it doesn't take). Otherwise the imports get underlined
in red while the code runs fine.

## Corpus

Source: nabilbank.com sitemap, 1,937 URLs.

Excluded by pattern (`DROP` in [crawl.py](crawl.py)), applied in this order:

| Excluded | Count | Why |
|---|---:|---|
| `/ne/*` | 968 | Nepali duplicates of English pages |
| `/merchants/*` | 549 | Near-identical template pages per shop |
| `/auction/*` | 105 | Time-bound notices, stale within weeks |
| `/csr/*` | 66 | Corporate content, not customer questions |
| `/offers/*` | 44 | Expiring promotions |

That leaves 205. An allowlist (`KEEP`) then narrows it to **190** — the
product, service, FAQ and content paths — dropping 15 more that are
either section indexes (`/product`, `/service`) or corporate pages
nobody asks a banking question about (board of directors, careers,
investor disclosures).

**Retrieved so far: 156 of 190 pages, 358k characters**, median page
1,126 characters.

## Notes from the build

**WAF block during crawling.** At 1 request/second the site's firewall
began returning a "Request Rejected" page with HTTP 200 — so failures
looked like short pages rather than errors. The crawler's
`len(text) < 200` guard caught them, which is the only reason the
corpus isn't quietly full of rejection notices. 156 of 190 pages
retrieved before the block.

**34 pages are still missing.** `crawl.py` is resumable (it reads back
`data/pages.jsonl` and skips what's there), so the fix is to raise
`DELAY_SECONDS` to 4 and re-run. Not done yet.

**The 12 FAQ subpages are among the losses.** Worth noting because FAQ
pages are the highest-value documents in a corpus like this — the bank
has already written out the real customer questions. `/faqs` itself did
come back, but at 295 characters it's an index stub, so the answers
live entirely in the 12 missing children.

**`branches` and `atms` were dropped before chunking.** Address lists
are a structured lookup problem, not a retrieval one, and between them
they were 81k chars — 22.7% of everything gathered — enough to distort
any chunk-level statistic. `data/pages.raw.backup.jsonl` keeps the
pre-removal crawl.

## Phase 2 — chunk

[chunk.py](chunk.py) turns `data/pages.jsonl` into `data/chunks.jsonl`.

**Parameters:** 800-char target, 150-char overlap, 100-char floor.
Split preference is paragraph → sentence → hard cut at whitespace, so
no chunk breaks mid-word. A chunk that would land under the floor is
merged into the one before it instead of emitted.

**Result: 532 chunks from 154 pages**, 332,932 chars — 20.2% more text
than the pages hold, which is the overlap being stored twice.

| | min | median | max |
|---|---:|---:|---:|
| chunks per page | 1 | 2 | 29 |
| chunk size (chars) | 158 | 675 | 801 |

50 pages are a single chunk; 7 produce more than 10. The two chunks at
801 chars exceed the target because a short tail was merged backwards —
the floor wins over the ceiling, deliberately. Nothing is under 100.

**What to fix in a v2, once there's a score to move:** the samples show
the extractor leaves navigation residue in the text ("Learn More",
"Apply Now") and flattens fee tables into bare alternating lines of
label and value, which reads fine to a human and badly to an embedding
model. Both are extraction problems in [crawl.py](crawl.py), not
chunking ones. Measure first.

## Phase 3 — embed and index

[embed.py](embed.py) embeds `data/chunks.jsonl`; [search.py](search.py)
queries it from the command line.

| | |
|---|---|
| Model | `all-MiniLM-L6-v2` (sentence-transformers) |
| Dimension | 384 |
| Array | `data/embeddings.npy`, float32, shape (532, 384), 0.8 MB |
| Metadata | `data/chunk_meta.jsonl`, 0.4 MB, row-aligned with the array |
| Embedding time | 5.4s for 532 chunks (99/sec), plus 3.0s to load the model |

**No vector database, deliberately.** 532 vectors is 0.8 MB; the whole
index loads into a numpy array and a query is one dot product against
all of it. Vectors are L2-normalised on save, so the dot product *is*
cosine similarity and there is no library between the question and the
ranking. Revisit at ~100x this size.

Row order is the contract between the two files: row `i` of the array
is line `i` of the metadata. `search.py` refuses to run if the counts
disagree.

### First look at retrieval quality

Three probe queries, before any evaluation harness exists:

| Query | Top score | Verdict |
|---|---:|---|
| documents required for a home loan | 0.63 | good — right page, right section |
| prepayment charges on housing loan | 0.70 | **wrong page first** — education loan outranks housing loan |
| minimum age for a credit card | 0.42 | miss — no result answers it |

Two failures worth keeping in mind:

**Near-duplicate loan products confuse ranking.** Housing, education,
auto and the two Ghar Karja products share near-identical fee tables,
so "prepayment charges on housing loan" scores education loan highest.
The embedding sees the fee-table language, not which product it belongs
to. A chunk that doesn't say what product it describes can't be ranked
against a product name — a case for prepending page title to chunk text.

**The credit card question has no answer in the corpus.** Top score
0.42 with nothing relevant is the index saying so. `/faqs/card` is one
of the 12 FAQ pages lost to the WAF block in Phase 1 — this is that gap
showing up as a retrieval failure, and an argument for finishing the
crawl before tuning anything.
