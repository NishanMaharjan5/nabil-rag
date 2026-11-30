# Nabil Bank RAG

A retrieval system over Nabil Bank's public website. Ask a banking
question, get an answer grounded in their own pages, with a link to
the source.

Built to learn retrieval and evaluation properly — the goal is not a
working chatbot but a measured one.

## Status

- [x] Phase 1 — gather (corpus incomplete; see notes)
- [x] Phase 2 — chunk
- [x] Phase 2b — recover the client-rendered FAQs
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
python faq_extract.py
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
| Array | `data/embeddings.npy`, float32, shape (743, 384), 1.1 MB |
| Metadata | `data/chunk_meta.jsonl`, 0.5 MB, row-aligned with the array |
| Embedding time | 5.8s for 743 chunks (129/sec), plus 2.2s to load the model |

**No vector database, deliberately.** 743 vectors is 1.1 MB; the whole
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
0.42 with nothing relevant is the index saying so. This one turned out
not to be a crawl failure at all: Phase 2b recovered the FAQ database
and `/faqs/card`'s category contains **zero** questions. The bank
publishes a card FAQ page with nothing in it. No amount of retrieval
work will answer this question, and an evaluation set should keep it
precisely for that reason — a system that invents a minimum age here is
worse than one that says it doesn't know.

## Phase 2b — recovering the client-rendered FAQs

[faq_extract.py](faq_extract.py) pulls the bank's FAQ database out of
the page's embedded JSON. **211 unique Q&A pairs**, from one request.

### The discovery

The 34 pages that produced no text were assumed WAF-blocked. They
weren't. They return HTTP 200 with clean HTML, and the prose genuinely
isn't in it — the site is a Next.js app that renders content in the
browser from a flight payload inside `<script>` tags. Stripping
`<script>` is right for prose extraction, so nothing in `crawl.py` was
broken; these pages just need a different reader.

All 11 `/faqs/<category>` pages ship the *same* 258 records — the whole
FAQ database — and filter by category client-side. Verified by parsing
each cached page and comparing question-id sets: union and intersection
are both 258.

### Why a parser and not a regex

Three structures had to be handled, and missing any one silently
halves the recovery:

1. `allCategories[].parent[].questions[]` — 217 pairs under subcategories
2. `allCategories[].faqQuestions.faqQuestion[]` — 41 pairs attached
   directly to a category. Found only because a question I had seen in
   the raw payload was missing from the parsed output.
3. 20 answers stored as a reference like `"$2b"`, resolved from a flight
   text chunk written `2b:T<hexlen>,<content>`. These are the
   document-requirement lists — account opening, KYC, POS merchantship —
   i.e. some of the most useful content in the set. A regex pass returns
   the literal string `$2b` as the answer and looks like it worked.

`faq_extract.py` raises `PayloadError` and exits non-zero if any
expected key is absent or any reference fails to resolve. It never falls
back to regex: on a blob like this, a half-matching regex produces
plausible wrong answers, which is worse than a crash.

258 pairs parsed, 47 questions repeated verbatim across categories,
**211 unique**.

| Category | Pairs |
|---|---:|
| `/faqs/merchant-acquiring` | 54 |
| `/faqs/digital-solutions` | 45 |
| `/faqs/account-opening` | 30 |
| `/faqs/nabil-sse` | 26 |
| `/faqs/share-loan` | 22 |
| `/faqs/deposits` | 11 |
| `/faqs/kyc-and-amlcft` | 11 |
| `/faqs/payments-for-convera` | 9 |
| `/faqs/login` | 3 |
| `/faqs/card` | **0** |
| `/faqs/loan-against-property-mortgage-loan` | **0** |

Two published FAQ pages are empty on the bank's side. `/faqs/card`
being one of them explains a retrieval failure recorded in Phase 3.

### What we cite, and a correction

Every pair is stored with `url` = `https://www.nabilbank.com/faqs`.

The original reason for this was that no category could be attributed,
so a per-category URL would be fabricated. **That reason was wrong.**
Parsing properly revealed each category carries a `slug`, and all 11
slugs match the real page URLs exactly — so `/faqs/<slug>` is derivable
from the payload and verifiable against the sitemap, not invented. Each
record therefore also carries `category_url`, and switching citations to
it is a one-line change.

`/faqs` remains the default for a different and weaker reason: it is the
page a human would actually land on to find any of these, and it is true
for all 211. The per-category URL is more precise and equally honest.
This is a decision, not a constraint.

### FAQ pairs bypass the chunker

Each pair becomes exactly one chunk, whatever its length — median 272
chars, max 2,252. They are already self-contained units of meaning;
splitting or merging them would destroy the only property that makes
them worth more than prose. Chunk text is `Q: ...\nA: ...`, because the
user's query matches the *question*, and the question is metadata the
crawled pages simply don't have.

Every chunk now carries `source`: `"page"` or `"faq"`, and `source` is
in `chunk_meta.jsonl`, so the two can be scored separately in Phase 6.

| | Chunks | Chars |
|---|---:|---:|
| Crawled pages | 532 | 332,932 |
| FAQ pairs | 211 | 78,775 |
| **Total** | **743** | **411,707** |

### Two things this creates

**Evaluation questions must be rewritten, not copied.** The FAQ
questions are now *in* the index, so an eval set that reuses their
wording measures string matching, not retrieval, and the score will look
excellent while meaning nothing. Probing "how do I register for
ViberBanking" returns that exact pair at 0.80 — impressive and
worthless as a measurement. Phase 6 questions must be in customer
phrasing, and ideally written by someone who hasn't read the FAQ text.

**11 of 743 chunks exceed the embedding model's input window.**
`all-MiniLM-L6-v2` truncates at 256 tokens; 6 page chunks and 5 FAQ
chunks are longer (worst: 391 tokens), so their tails are silently
ignored at embed time. The 800-char page target sits safely inside the
window — about 200 tokens — but unchunked FAQ pairs are not bounded by
it. Small enough to accept for a v1, and worth remembering before
concluding anything from a failed retrieval on a long answer.
