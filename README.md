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

Plus `/branches` and `/atms` — address lists are a structured-lookup
problem, not a retrieval one, and together they were 81k chars, 23% of
everything gathered. They live in `DROP` rather than being deleted
after the fact, because a resumed crawl happily re-fetches anything the
curation rules still accept. (It did, once. Hence the rule.)

That leaves 203. An allowlist (`KEEP`) then narrows it to **188** — the
product, service, FAQ and content paths — dropping 15 more that are
either section indexes (`/product`, `/service`) or corporate pages
nobody asks a banking question about (board of directors, careers,
investor disclosures).

**Usable corpus: 154 of 188 pages, 277k characters**, median page
1,106 characters. The other 34 are explained below.

## Notes from the build

**WAF block during crawling.** At 1 request/second the site's firewall
returns a "Request Rejected" page with HTTP 200 — so a block looks like
a short page rather than an error. `fetch()` now checks the body for
`Request Rejected` / `Your support ID is` and stops the whole run after
3 consecutive blocks. We respect the block rather than work around it.

**The 34 missing pages were never a WAF problem.** This was the
working theory and it was wrong. Re-running at 4 s/request with block
detection in place: **0 blocks, 0 pages recovered.** The pages come
back HTTP 200 and clean, and the text genuinely isn't in the HTML the
server sends — the site renders content client-side from a JSON payload
embedded in `<script>` tags. `/faqs/card` ships 1.18 MB of HTML whose
extractable text is 126 characters of "We're Listening!" footer.

Stripping `<script>` is correct for prose extraction, so this isn't a
bug in `extract()` either. It's a different class of page needing a
different reader.

Breakdown of the 34:

| | Count | What it is |
|---|---:|---|
| FAQ payload pages | 11 | Content is there, as JSON in a script tag |
| Genuinely thin | 21 | Server HTML has nothing; several say "Tobe updated" |
| HTTP 404 | 2 | Dead sitemap entries |

**The FAQ pages are recoverable, and the payload is a gift.** All 11
`/faqs/<category>` pages ship an *identical* payload containing the
bank's entire FAQ database — 258 `question`/`answer` records, 219 of
them unique, ~46k chars of answers, mean answer 209 chars. The site
filters by category in the browser. So one fetch yields every FAQ the
bank has written, already structured as question/answer pairs, which is
the best-shaped document a retrieval corpus can get.

Not yet implemented. Two things to settle first: the payload is a
Next.js flight blob, so regex parsing is brittle and locating the JSON
array properly is better; and since all 11 pages carry the same data,
there's no reliable category field to decide *which* URL a recovered
pair should cite. `/faqs` is the honest fallback.

**Correction to an earlier note in this file:** it said 12 FAQ pages
were lost to the WAF. It's 11 subpages, lost to client-side rendering;
`/faqs` itself was retrieved but is a 295-char stub.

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
of the 11 pages whose content never reached the corpus — see the
client-side-rendering note above. Worth knowing that recovering the FAQ
payload may *still* not answer this one: the only age-related answer in
all 219 pairs is about an SSE certificate course, not cards.
