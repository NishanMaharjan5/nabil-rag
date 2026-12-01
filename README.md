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
- [x] Phase 5 — generate (baseline: local 7B, unusable — see below)
- [x] Phase 6a/b/c — evaluation set, baseline, experiment 1
- [ ] Phase 6 — evaluate (continuing)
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

## Phase 6c — experiment 1: prepending the title before embedding

One change: [embed.py](embed.py) prepends the chunk's title to the text it
sends to the model — the page title for page chunks, the category name for
FAQ chunks. **The stored text is unchanged**, so nothing that gets shown or
cited carries a bolted-on title; only the vector moves. Verified by
diffing `chunk_meta.jsonl` against the baseline: byte-identical.

Same chunks, same model, same k, same frozen eval set, same `evaluate.py`.

### Overall, 46 answerable questions

| | baseline | prepended | delta |
|---|---:|---:|---:|
| recall@1 | 0.652 | 0.739 | +0.087 |
| recall@3 | 0.826 | 0.891 | +0.065 |
| recall@5 | 0.870 | **0.957** | +0.087 |
| MRR@5 | 0.745 | 0.823 | +0.078 |

Both columns were re-run after the q46 label correction below; the figures
first published here were computed over 45 answerable questions.

### By category

| category | n | R@1 base → prep | R@5 base → prep | MRR@5 base → prep |
|---|---:|---|---|---|
| fees | 12 | 0.67 → **0.58** | 0.92 → 1.00 | 0.767 → 0.753 |
| documents | 5 | 0.60 → 0.80 | 0.60 → **1.00** | 0.600 → 0.850 |
| features | 7 | 0.57 → 0.71 | 0.86 → 0.86 | 0.714 → 0.750 |
| eligibility | 7 | 0.71 → 0.86 | 1.00 → 1.00 | 0.821 → 0.905 |
| process | 15 | 0.67 → 0.80 | 0.87 → 0.93 | 0.756 → 0.867 |

`documents` — the worst category at baseline and the one that didn't
improve with k — goes from 0.60 to 1.00 at R@5. `fees` is the only
category to get *worse* at rank 1.

### Fixed, and broken

Counting both directions, per k, on paired questions:

| | fixed | broken | net | exact two-sided p |
|---|---:|---:|---:|---:|
| recall@1 | 5 | 1 | +4 | 0.219 |
| recall@3 | 5 | 2 | +3 | 0.453 |
| recall@5 | 4 | 0 | +4 | 0.125 |

Of the 6 baseline failures, **4 are fixed** (q10, q38, q44, q45) and 2 still
fail (q23 "which acounts dont need a branch visit", q27 "sending money home
… from overseas" — still answered with *domestic* remittance).

Regressions are real and would have been invisible in a fixes-only report:
q36 (home-loan prepayment) fell from rank 2 to 5, q41 (safe deposit locker)
from 2 to 4, q08 from 1 to 2. All three are cases where a *generic* title
now competes with the specific chunk content. The relabelled q46 lands on the
fixed side at rank 1 (2 → 1), which is the only reason recall@1's net moved
from +3 to +4.

### Score distributions — no change in separation

| | answerable median | unanswerable median | unanswerable max | answerable below that max |
|---|---:|---:|---:|---:|
| baseline | 0.5120 | 0.5363 | 0.6128 | 36/46 |
| prepended | 0.5254 | 0.5423 | 0.6196 | 37/46 |

Still fully overlapping, and the unanswerable median is still *above* the
answerable median. Prepending does nothing for the ability to say "I don't
know", which is a separate problem from ranking.

### Verdict: keep — but the gain is not established

**The deltas are within noise on n=46.** No k reaches significance
(p = 0.219 / 0.453 / 0.125), and recall@1 moves by four questions, which
one unlucky label would nearly erase — as the q46 relabel, which moved that
net from +3 to +4, demonstrates in the other direction. What makes it worth keeping is the shape
rather than the size: **4 fixed and 0 broken at R@5**, improvement in four
of five categories, and no cost — the same 743 chunks, the same 5.8s embed,
no change to what gets cited. Kept as the new default on those grounds, not
because it was shown to work. A larger eval set is the prerequisite for
claiming it does.

## Phase 5 — generation with an abstention gate

[answer.py](answer.py): retrieve 5 chunks, ask a model whether they actually
contain the answer, and only then generate. The gate exists because Phase 6b
proved a similarity threshold cannot do this job — answerable and unanswerable
best-match scores overlap completely.

**Model: `qwen2.5:7b` via Ollama, local.** No API credential was available, and
a small local model is the right baseline anyway: the project's question is
whether cheap retrieval plus a cheap model holds up. One config value
([answer.py](answer.py) line 33, `MODEL = "provider:model"`) switches it.

### Result: the schema held perfectly and the judgment did not

| | |
|---|---|
| Gate JSON unparseable | **0 of 50** |
| Correctly abstained on unanswerable | 5/5 as labelled (4/4 truly — see below) |
| **Wrongly abstained on answerable** | **37 of 45 — a 82.2% false abstention rate** |
| Questions actually answered | 8 of 45 |

The thing I expected to break didn't. `qwen2.5:7b` produced valid
schema-conforming JSON 50 times out of 50 under Ollama's `format` constraint.
Structured output is not the problem with small models here.

What broke is the judgment. The gate withheld a usable answer four times out of
five. Retrieval had found an acceptable source for 95.7% of these questions
(Phase 6c), so nearly every one of those 37 refusals sat on top of passages
that contained the answer.

Four of the refusals contradict themselves in their own stated reason:

- q13: *"Passages 1 and 2 provide a list of features available on the Nabil
  SmartBank app, **which directly answers the customer's question**. However,
  passages 3, 4, and 5 are about different products"* → voted false.
- q17: *"Passages 1 and 3 mention the loan amount range and tenure, but
  passages 2, 3, 4, and 5 do not"* → voted false.
- q22, q24: same shape.

The model is grading each of the five passages separately and refusing unless
all of them are relevant. The gate prompt invites this — it says "say false
when the passages are about a related but different product or topic", which
is meant to describe the set and reads naturally as a per-passage test. The
prompt was **not** tuned after seeing these results; this run is the baseline.

### Latency, which local inference makes a real constraint

| | median | max |
|---|---:|---:|
| Total per question | **13.7s** | 43.8s |
| Gate call alone | 12.3s | 43.8s |
| Answered path (gate + generate) | 22.5s | 38.3s |
| Retrieval | 9ms | — |

Retrieval is 0.07% of the wall clock. Everything else is the 7B model. A
13-second median for a banking FAQ lookup is not shippable, and the median
flatters it: 42 of 50 questions took the cheap path of abstaining without
generating anything.

Token cost is $0.00 — but "free" is the wrong word. The real price is 4.6 GB
of resident GPU memory on an 8 GB machine, which is why `run_eval` embeds all
questions first, releases the embedder, and only then calls the model: loading
both at once raises `torch.OutOfMemoryError`. The embedder is pinned to CPU for
the same reason. The single-question path still loads both and may not fit.

### Verdict

**Not usable as a product, and the bottleneck is the gate, not retrieval.**
Retrieval reaches 0.957 recall@5; the system answers 18% of the questions it
has the material to answer. An abstention gate that withholds four of five
good answers is worse than no gate — the Phase 6b distributions showed a
threshold can't separate these two populations, and this shows a small model
asked to judge in one pass doesn't either. Next experiment is the gate prompt
(one change, same 50 questions, same measurement), then the same run against a
frontier model so the model and the prompt are separable.

### A labelling error this run exposed, and corrected

**q46 "whats the minimum age to get a credit card" was labelled out-of-scope
and is answerable.** Both domestic credit card pages state `Eligibility Nepali
National Minimum age requirement: 21 years`. The gate found it, quoted it, and
then refused on the grounds that it was "for a domestic credit card, not a
general credit card".

Two earlier notes in this README claimed that question had no answer in the
corpus. They were wrong. The Phase 2b check used the regex
`credit card.{0,200}(minimum age|18 years|21 years)`, and the page's wording
puts 110 characters between the two, so it matched nothing — an absence of
evidence read as evidence of absence.

The label is now corrected (`out_of_scope` → `eligibility`, with both card
pages as acceptable URLs) and Phases 6b and 6c were re-run. Correcting a
provably wrong label is not the same thing as tuning the eval set against
results: the evidence is a literal string on two indexed pages, it would have
been wrong on the day the question was written, and the commit that fixes it
([`git log data/eval_set.jsonl`](data/eval_set.jsonl)) is separate from and
later than the measurements it changes, so the history shows both numbers.

What changed:

- **Phase 5 gate**: q46 is a false abstention, not a correct one —
  4/4 on truly-unanswerable, and 38 of 46 answerable withheld (82.6%).
- **Phase 6b baseline**: recall@1 0.667 → 0.652, MRR@5 0.751 → 0.745. It went
  *down*, because q46 ranks 2 in the no-prepend index — adding one answerable
  question that misses at rank 1 lowers the rate. A prediction written in this
  README before the re-run said it would rise; that prediction read the 0.4746
  top-1 hit off the *title-prepended* index and wrongly attributed it to the
  baseline.
- **Phase 6c prepended**: recall@1 0.733 → 0.739, R@5 0.956 → 0.957,
  MRR@5 0.819 → 0.823. Up, because q46 ranks 1 there.
- So the correction slightly *widens* the title-prepending gap it was
  supposed to be neutral about: recall@1 delta +0.067 → +0.087.
