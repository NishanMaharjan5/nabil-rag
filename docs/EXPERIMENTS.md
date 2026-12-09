# Experiments log

The chronological record of this project: every phase, every measurement, the
predictions written before each run, and the results that disagreed with them.
Kept in full because the point of the project was to measure, and a log that
drops the failures is not a record.

[← back to the README](../README.md)

---

## Running the demo

A web front end over the same pipeline the rest of this README measures.
Nothing is deployed; it runs on localhost.

```bash
source venv/bin/activate
brew services start ollama          # the gate and the answer both need it
uvicorn app:app --reload            # then open http://127.0.0.1:8000
```

Expect **~25 seconds** for an answered question on the local 7B model and
**~12 seconds** for a refusal, which is the gate alone. The page shows the
split, because that split is the project's main finding: retrieval is
milliseconds, the model calls are everything.

Measured through the running server, retrieval came in at **31ms, 535ms and
267ms** over three consecutive requests — not the 7-10ms the eval runs report.
The difference is not the search. In a plain process, with the 7B model
resident on the GPU but idle, ten successive searches took 13, 8, 8, 7, 7, 7,
7, 7, 7, 7ms; the slow readings in the server all landed immediately after a
12-second gate call, which is CPU contention on an 8 GB machine, not vector
maths. A first encode after loading also costs ~170ms of lazy init, so the
app does one throwaway encode at startup to keep the demo's first question
from looking twenty times slower than the rest. Either way retrieval is
**under 2% of what a customer waits for**, which is the point.

| route | |
|---|---|
| `GET /` | the page — [static/index.html](static/index.html), one file, plain CSS and JS, no framework |
| `POST /ask` | `{question}` → `{answered, answer, sources, latency_ms, sources_cited, timings_ms}` |
| `POST /ask/stream` | the same pipeline as server-sent events, which is what the page uses |
| `GET /health` | model name and index size |

[app.py](app.py) owns no retrieval, gate or generation logic. It loads the
index once at startup and calls `answer.py`'s own functions — `answer()` for
the blocking route, `gate()` plus `generate_stream()` for the streaming one —
so the demo cannot drift from what was measured. The generation prompt is now
defined once, in `answer_prompt()`, and shared by both paths for the same
reason.

**Streaming was worth doing.** Ollama's `/api/chat` streams NDJSON with
`"stream": true`, so `generate_stream()` is about fifteen lines and the page
reads it over SSE. The structure of the pipeline makes it only partly useful,
and that is honest rather than a flaw: retrieval and the gate must both finish
before a single word can be written, since the gate's entire job is deciding
whether to write one. So the first ~12 seconds are a three-step progress list
(search · gate · write) with the measured milliseconds filling in beside each
step, and the answer then types out token by token. The 25-second wait feels
like two short waits instead of one long one. Non-Ollama providers fall back
to the blocking call and emit one chunk, so the route needs no branch.

Three things the page does on purpose:

- **An abstention is not an error.** It gets its own calm slate-blue panel —
  "Nabil's website doesn't cover this." — with the gate's own one-line reason
  under it, and no sources, because an abstention claims nothing and the pages
  that were searched are not evidence for a refusal. Refusing is this
  system's most-tested behaviour; it should not look like a crash.
- **Citations are rendered, not rewritten.** The model emits a full URL in
  brackets after each factual claim. The page shows those as small numbered
  links and lists the URLs in full underneath; the answer text itself is
  untouched.
- **A missing citation is labelled.** 5% of answered questions still cite no
  URL. When that happens the heading reads "Pages retrieved — the answer cited
  none" instead of "Sources", so retrieval is never passed off as citation.

One local model and one 8 GB machine, so a lock serialises the model calls: a
second question waits for the first rather than swapping the weights in and
out. Concurrency is not a thing this demo claims.

### Testing it

```bash
pytest -q                 # ~1 minute; needs Ollama running and the index built
```

[tests/test_app.py](tests/test_app.py) runs `POST /ask` end to end on two
questions from the frozen eval set — q09 (answerable) and q47 (unanswerable) —
with real embeddings, the real gate and the real model. Nothing is mocked: a
mocked gate would test nothing, since the gate's judgment is the only part of
this system that has ever been the problem. The tests skip with a reason when
Ollama is not running. They assert the contract rather than the wording —
answered/declined, that every source is a followable `nabilbank.com` URL, that
an abstention carries no sources and pays nothing for generation, and that
retrieval stays under 2 seconds.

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
| Correctly abstained on unanswerable | **4 of 4** |
| **Wrongly abstained on answerable** | **38 of 46 — a 82.6% false abstention rate** |
| Questions actually answered | 8 of 46 |

(Denominators are the corrected labels — see the q46 section at the end. As
first published, with q46 miscounted as unanswerable, this read 5/5 and
37 of 45.)

The thing I expected to break didn't. `qwen2.5:7b` produced valid
schema-conforming JSON 50 times out of 50 under Ollama's `format` constraint.
Structured output is not the problem with small models here.

What broke is the judgment. The gate withheld a usable answer four times out of
five. Retrieval had found an acceptable source for 95.7% of these questions
(Phase 6c), so nearly every one of those 38 refusals sat on top of passages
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

Latency and the GPU-memory constraint are reported once, for both runs
together, in the experiment below.

### Verdict on the first run

**Not usable as a product, and the bottleneck is the gate, not retrieval.**
Retrieval reaches 0.957 recall@5; the system answers 17% of the questions it
has the material to answer. An abstention gate that withholds four of five
good answers is worse than no gate — the Phase 6b distributions showed a
threshold can't separate these two populations, and this showed a small model
asked to judge in one pass didn't either.

## Phase 5b — experiment 2: a set-level gate prompt

One change, derived from the diagnosis above rather than from the scores: the
gate judged the five passages **one at a time**, so the prompt was rewritten to
make the unit of judgment explicit.

```
Judge the passages AS A SET, not one at a time. Answer true if any single
passage, or several of them read together, contain enough to answer the
question. Answer false only if none of them do.

Retrieval returns the closest matches it can find, so some of the passages
will be about other products or topics. That is expected and is not a reason
to refuse. One passage containing the answer is enough, however irrelevant
the others are.
```

The cost-asymmetry paragraph is byte-identical to v1, so the two runs differ
in one place and a set-level fix is not confounded with a change in how the
model weighs the two directions of error. Same model, same index, same frozen
50, same code path. The v1 per-question output is kept at
`data/answer_results_gate_v1.json` so the comparison is a file diff.

**This was measured once and not iterated.** Tuning a prompt against 50
questions until the number looks good measures the fit to those 50 questions
and nothing else.

### Result

| | v1 (per-passage) | v2 (set-level) |
|---|---:|---:|
| Gate JSON unparseable | 0 / 50 | **0 / 50** |
| Correctly abstained on unanswerable | 4 / 4 | **4 / 4** |
| **False abstention on answerable** | 38 / 46 — **82.6%** | 7 / 46 — **15.2%** |
| Questions answered | 8 | **39** |

**31 questions flipped from refused to answered. None flipped the other way,
and no unanswerable question was answered.** A monotone improvement is a
suspicious result, so the direction worth stating plainly is the one that
didn't move: all four genuinely unanswerable questions were still refused, so
the 67-point drop in false abstention did not buy itself with a single false
answer on the out-of-scope set. On four questions, though, that set is too
small to show the cost even if it exists.

The seven remaining false abstentions are no longer self-contradictory. Each
now gives a reason of the form "none of the passages state X", and on
inspection most are correct that the *specific* fact is missing while an
acceptable URL is in the top 5 — q04 (per-payment fee on corporatePAY),
q08 (whether Nabil adds a cut to a Convera transfer), q39 (today's dollar
buying rate). These are label-level disagreements about what counts as
answered, not reasoning failures. q39 is simply right: the corpus has a rate
table, not today's rate.

### What the open gate exposed: answers are now the weak link

With 39 answers to look at instead of 8, the failure mode moved downstream.

- **Citations: 0 of 39 answers cite a URL that wasn't retrieved.** No
  fabricated sources. Checked mechanically against each answer's own top-5.
- **11 of 39 answers carry no citation at all**, despite the answer prompt
  requiring one per claim. q46 cites `[passage 1] [passage 2]` — correct
  content, useless to a customer. The answer prompt was not touched in this
  experiment, so this is a standing instruction-following gap in the 7B model.
- **Numbers get misattributed.** q38 ("what rate do savings accounts pay
  right now") answers "For NPR savings accounts, the rate is 2.80%". Every
  figure in that answer is in the passages, but 2.80 is the rate for three
  *named products* (Nabil Gold Savings, Corporate Super Savings, Nabil Gold
  Payroll Savings), and the answer presents it as the general NPR rate. The
  claimed NRN savings figure of 3.50% is the NRN *Fixed Deposit* USD rate.
  This is the flattened-table problem from Phase 1 arriving at the customer:
  a rate table scraped into one line of prose loses which rate belongs to
  which product, and the model cannot recover it.

Answer correctness was **not** graded across the 39 — only citation integrity
was measured, and two answers were checked by hand. Grading them needs a
rubric and a grader, which is the next measurement, not this one.

### Two more labels look too narrow

q23 and q27 are the only two questions answered where retrieval found none of
their acceptable URLs in the top 5 — so these are the cases where a wrong
answer was most likely. Both answers turn out to be grounded and reasonable:

- q23 "which acounts dont need a branch visit" is answered from
  `/service/branchless-banking`, which does answer it; the label allows only
  `/faqs`.
- q27 "sending money home … from overseas" is answered from
  `/content/remittance`, which does list Western Union and Nabil Remit as the
  international partners; the label allows only `/faqs` and
  `/product/international-remittance`.

Flagged, not applied. Unlike q46 these are judgment calls about label
breadth rather than provable errors, and widening a label after seeing which
URLs a run retrieved is how an eval set quietly stops being a test.

### Latency, both runs — which local inference makes a real constraint

| | v1 median | v1 max | v2 median | v2 max |
|---|---:|---:|---:|---:|
| **Total, all 50** | 13.6s | 43.8s | **25.5s** | 42.7s |
| Total, answered only | 22.5s | 38.3s | 27.5s | 42.7s |
| Gate call, all 50 | 12.3s | 43.8s | 12.0s | 33.9s |
| Generation, answered only | 13.2s | 21.4s | 13.8s | 21.8s |
| **Retrieval** | **9ms** | — | **10ms** | — |

Generation costs the same per answer in both runs (13.2s → 13.8s); all the
movement in the headline median is the gate choosing to generate 31 more
times.

**Retrieval is 9ms against a 12.3s gate — 0.07% of the wall clock.** Every
engineering instinct about a retrieval system points at the retrieval, and in
this system it is free. The whole budget is two sequential 7B calls, and the
gate pays its 12 seconds on every question including the ones it refuses.

v1's 13.6s median was an artefact of refusing: 42 of 50 questions skipped
generation entirely. Fixing the gate nearly doubled the median latency by
making the system do the work it was supposed to be doing. 25s is not
shippable either, but it is now an honest number.

Token cost is $0.00 — but "free" is the wrong word. The real price is 4.6 GB
of resident GPU memory on an 8 GB machine, which is why `run_eval` embeds all
questions first, releases the embedder, and only then calls the model: loading
both at once raises `torch.OutOfMemoryError`. The embedder is pinned to CPU for
the same reason. The single-question path still loads both and may not fit.

### Verdict: keep the revision

The gate went from unusable to plausibly usable on one prompt change, and the
error it was built to prevent did not appear on the out-of-scope set. What the
run does **not** establish is that the 39 answers are correct — one of the two
inspected closely misattributes a rate — so "15.2% false abstention" is a
measurement of the gate, not of the system.

It also leaves the original question open. A 7B model with a badly-worded
prompt looked like a model failure and was a prompt failure. Separating the
two needs the same 50 questions on a frontier model with this same prompt,
which is the pending comparison below.

## Model comparison — pending, no credential

The headline comparison this project is for — *does a free local model plus
good retrieval hold up against paid frontier models* — needs an Anthropic
API key, which this machine does not have (`ANTHROPIC_API_KEY` unset, no
`.env`, no `ant auth login` profile). It is left as a gap rather than filled
with an estimate.

It is two commands when a credential exists, with no code edit, and each run
writes its own result file named after the model so a comparison cannot
overwrite itself:

```bash
python answer.py --eval --model anthropic:claude-haiku-5-5
python answer.py --eval --model anthropic:claude-opus-5-5
# -> data/answer_results_anthropic_claude-haiku-5-5.json, …opus…, and
#    data/answer_results.json as the most recent run
```

Both must run on the **revised** (v2, set-level) gate prompt, or the model and
the prompt are confounded again — which is the whole point of the comparison:
a 7B model with a badly-worded prompt looked like a model failure and was a
prompt failure. Three-way on accuracy, false abstention, latency and cost.

Rough cost at Haiku 5.5 pricing ($0.10/$0.50 per MTok) and this run's ~1.7k
median tokens per question: well under a cent for 50 questions. Latency is the
interesting axis, not price — the local run spends 12s on the gate alone, and
an API call has no 4.6 GB resident-memory cost at all.

## Phase 6d — citations, and grading answer correctness

Phase 5b opened the gate and moved the weak link downstream: 39 answers to
check instead of 8. This phase fixes the citation gap, then builds the
machinery to grade correctness, which is the metric the project has been
missing. Retrieval recall says an acceptable source was *found*; it says
nothing about whether the answer built on it is true.

### Citations

The answer prompt's citation rule was one line ("cite the source URL for each
claim"). It now names the mechanism — copy the passage's `source:` URL — and
forbids the failure seen in Phase 5b: citing a passage by number, which the
customer cannot follow.

| | before | after |
|---|---:|---:|
| Answered questions | 39 | 39 |
| **At least one real URL** | 28/39 (72%) | **37/39 (95%)** |
| No URL at all | 11 | **2** |
| Still cites `[passage N]` | 9 | 4 |
| Cites a URL that was not retrieved | 0 | **0** |

The four remaining `[passage N]` citations all point at a *procedure* or a
*contact detail* rather than a figure — q45 cites "[passage 1]" for a
grievance officer's name. The new rule ends with a list ("a fee, rate, age,
amount, document, step or eligibility rule"), and the model followed the list
instead of the principle. Enumerating invited the gap.

**The gate reproduced exactly**: 4/4 on unanswerable, the same 7 false
abstentions, the same qids, the same reasons, with gate input byte-identical
between runs. Temperature 0 is reproducible here, which is worth knowing
before attributing any later difference to a change.

The change was **not** content-neutral, though. q38's answer text differs
substantially between the two runs — it no longer states the NPR 2.80% figure
quoted in Phase 5b. A prompt edit aimed at citation format changed what the
model said, so the two runs are not otherwise-identical twins.

### Numeric fidelity: every digit real, one attribution wrong

[numeric_check.py](numeric_check.py) asks the one question about numbers that
needs no judgement: does every figure an answer states appear, digit for
digit, in the passages that answer was written from? Numbers inside URLs and
inside bracketed citation markers are excluded — they are pointers, not
claims.

| | |
|---|---|
| Answers containing a number | **17 of 39** (44%) |
| Numeric tokens stated | 45 |
| **Present in their own sources** | **45 (100%)** |
| Absent (fabricated or garbled) | **0** |

Two apparent fabrications were bugs in the checker, not the model, and both
are fixed: `NPR 1, 00,000` (a stray space in the crawled source text) and
`05:30` against the answer's `5:30` (leading zeros were not normalised).
Shipping a checker that reports formatting differences as fabrication would
have been worse than shipping no checker.

Presence is necessary, not sufficient. Attribution was then checked by reading
all 17 answers against their passages:

**16 of 17 attribute every figure correctly. The one failure is q38**, and it
fails three ways at once:

- *"GBP, EUR and AUD … ranging from 0.25% to 0.50%"* — the FCY savings table
  in the passages says **GBP 1.50, EUR 0.25, AUD 0.10**. The 0.50 figures are
  from the **fixed deposit** table, a different product.
- *"For NRN savings accounts, the rate is 2.77%"* — 2.77 is the Corporate
  Premium Savings rate. No NRN savings rate appears in the passages at all.
- It never answers what was asked: the plain NPR savings rate.

Every digit is real and every attachment is wrong. This is the flattened rate
table from Phase 1 reaching the customer: a table scraped into one line of
prose loses which rate belongs to which product, and the model cannot recover
what the extraction destroyed. **Not fixed yet — measured first.**

One suspected fabrication was investigated and cleared: q35 cites
`customercare@nabilbank.com` where the adjacent text says
`card@nabilbank.com`, but the address does appear in another of that
question's passages.

### The correctness grader

[judge.py](judge.py) grades an answer against the question and the passages it
was written from, on four labels — `correct`, `partially_correct`, `wrong`,
`unsupported` — with `wrong` defined to include misattribution specifically,
since that is this corpus's characteristic failure. The judge does **not** see
the eval set's expected URLs, whether retrieval succeeded, or the hand grades.

The protocol, which is the point of the exercise:

1. 25 of the 39 answered questions are sampled and graded **by hand** — by the
   project's author, not by me. The sheet is
   [data/hand_grade_sheet.md](data/hand_grade_sheet.md), with all five
   passages per question.
2. The judge runs on the same model as the pipeline (`qwen2.5:7b`) and its
   grades are committed **before** the hand grades exist, so the timestamps
   rule out contamination in either direction.
3. Agreement is measured as raw agreement **and Cohen's kappa**. If agreement
   is poor the judge is unusable and gets reported as unusable — an
   LLM-as-judge that disagrees with the only ground truth available measures
   nothing, however convenient its output.
4. Only if agreement holds does the judge's breakdown over all 39 get
   reported.

Judge run: **0 of 39 outputs failed to parse**, median 12.9s per grade, 499s
total. The schema held as reliably as the gate's.

The sample is **25 questions**, built in two passes. The first 15 were
deliberately fee-weighted — q38 plus every answered fees question — because
fees is where the flattened rate tables live. That left process at 1 of its 13
answered questions and features at 1 of 7, so 10 more were added, allocated to
the categories furthest below their share of the answered set and taking
numeric answers first within each (q38, the one misattribution found by hand,
was numeric). The first 15 are byte-identical across the two passes, which the
history shows.

| category | answered | in sample |
|---|---:|---:|
| fees | 9 | 9 |
| process | 13 | 7 |
| features | 7 | 4 |
| eligibility | 6 | 3 |
| documents | 4 | 2 |
| **total** | **39** | **25** |

13 of the 25 state a figure. The sample is still **not** representative of the
39 — fees is over-weighted on purpose — so it can measure agreement between
two raters and cannot estimate a correctness rate. With n=25 and four labels,
kappa will still have a wide interval: enough to detect a badly broken judge,
not enough to certify a good one.

### Agreement: the judge is not usable

All 25 were hand-graded, with a written reason per grade
([data/hand_grades.json](data/hand_grades.json); the reasons are kept because
they are what makes a disagreement readable).

| | correct | partially correct | wrong | unsupported |
|---|---:|---:|---:|---:|
| hand | 14 | 8 | 3 | 0 |
| judge (same 25) | 23 | 0 | 1 | 1 |

- **raw agreement 0.600** (15/25)
- **Cohen's kappa 0.167**

That is poor — barely above chance for this label distribution — so the judge
is **not used**, and the breakdown over all 39 is not reported as a
correctness measure. The whole point of measuring agreement first was to be
able to say that.

The failure has a shape, and it is not randomness:

- **9 of the 10 disagreements are the judge being more lenient**, 1 stricter.
  It is biased, not noisy.
- **The judge never once used `partially_correct`** — not on these 25, and
  only once across all 39. Its working definition of `correct` is "every claim
  I can check is in the passages", which is the *faithfulness* half of the
  label. It does not ask whether the answer covered the question. Seven of the
  eight answers hand-graded partially correct were called correct, and in each
  case the judge's own reason confirms the claims it did check rather than
  noticing what was left out (q05: the Rs. 500 minimum is right, the
  Rs. 15,000 interest threshold in the same passage is missing; q15: the
  verification steps are right, the OTP and the two micro-deposit amounts are
  not there).
- **Two of the three answers hand-graded wrong were called correct**, both for
  the same reason: the judge accepted the answer's claim that the passages
  lack something they contain (q20, prepayment, where the education loan
  passage states the conditions) or answered-the-wrong-question (q35, which
  gives the merchant payment procedure instead of the dispute procedure). The
  rubric covers both cases in words; the model does not apply them.
- It agreed on **q38**, the one misattribution found by hand — the most
  obvious error in the set, where a fixed-deposit rate is quoted as a savings
  rate. Catching the blatant case is not evidence of a usable grader.

Collapsing to a binary (correct / not correct) does not rescue it: agreement
0.640, kappa 0.199. On the 13 numeric answers it agreed on 9.

Three readings are consistent with this, and the measurement does not separate
them: the 7B model is too weak to grade; the rubric's four labels need the
`partially_correct` boundary stated far more concretely than prose definitions
manage; or completeness is simply not checkable from the passages without
knowing what else the page said. The honest next step is a stronger judge on
the *same* 25 hand grades — which is a second use of the same ground truth, so
it measures that judge and nothing more.

### What the hand grades say on their own

They are 25 of 39, fee-weighted on purpose, so this is not a correctness rate
for the pipeline. As a description of the sample:

| label | n | what it looks like |
|---|---:|---|
| correct | 14 | fees and documents questions where the figure sits in one passage |
| partially correct | 8 | right as far as it goes; omits a threshold, a step, or an OTP stage present in the retrieved passages |
| wrong | 3 | q38 misattributed rate · q35 wrong procedure · q20 claims the passages lack what they state |

The dominant failure is **incompleteness, not fabrication** — consistent with
Phase 6d part 1, where 0 of 39 answers cited a URL that was not retrieved and
all 45 numeric tokens appeared in the sources. The model is not inventing; it
is under-reading passages it was handed.

### Judge v2 — two binary calls, with the label derived

One principled redesign off the v1 diagnosis, one measurement, no iterating —
the same rule the gate prompt got. v1 conflated two questions into one
four-way label, so v2 asks them separately, each its own call with its own
schema, and the label is computed in Python rather than requested:

| call | asks | schema |
|---|---|---|
| faithfulness | is every claim in the passages, and attached to the right product? | `faithful` bool + `problem` ∈ none/contradicted/misattributed/absent |
| completeness | list what the question requires, then mark each item `in_passages` / `in_answer` | array of items; **no** boolean asked for |

`complete` is derived as "no item the passages contain and the answer omits".
The four labels follow mechanically: unfaithful+absent → `unsupported`,
unfaithful otherwise → `wrong`, faithful+complete → `correct`,
faithful+incomplete → `partially_correct`. The faithfulness call is told
explicitly not to judge coverage, and that an answer stating only part of what
the passages contain is still faithful.

**This is a second use of the same 25 hand grades, so the result is weaker
evidence than the first measurement.** The first run was a clean test: the
judge was built before the grades existed. This one was built after reading
where v1 failed, and v1's failures were read off these same items. Nothing
here was tuned per-question, and the one obvious carve-out was deliberately
not made (see q20 below) — but the design was chosen with knowledge of the
yardstick, and no amount of care undoes that. Only fresh hand grades can test
v2 properly.

| | raw agreement | Cohen's kappa |
|---|---:|---:|
| v1, one four-way label | 0.625 | 0.188 |
| v2, two binary calls | **0.708** | **0.436** |

(Both on the 24 items v2 could grade, so the v1 figures differ slightly from
the 25-item run above.) Bootstrap 95% interval on v2's kappa: **0.14 to
0.71** — the point estimate moved a long way, and the interval still spans
"useless" to "good". n=24 cannot settle it.

**The first parse failure in the project.** q20's faithfulness call returned a
truncated JSON string (`Unterminated string`), so q20 has no v2 label. 1 of 25
calls, counted and not retried, same rule as the gate. The gate held 50/50 and
v1 held 39/39; the difference here is that v2's prompts ask for free-text
reasons and a requirement list, so the outputs are long enough to hit the
generation cap.

Confusion (rows = hand, cols = judge):

| | correct | partially | unsupported | wrong |
|---|---:|---:|---:|---:|
| correct (14) | 14 | 0 | 0 | 0 |
| partially correct (8) | 5 | 1 | 2 | 0 |
| wrong (2 gradable) | 0 | 0 | 0 | 2 |

What improved, and it is not nothing:

- **Both hand-wrong answers it could grade came back wrong** — q38's
  misattributed rate and q35's wrong-procedure answer. v1 caught 1 of 3.
- **It used `partially_correct`**, once (q06, omitting the minimum balance),
  having never used it in 39 v1 grades.
- **Two disagreements are now in the strict direction** (q02 and q25, called
  `unsupported`), where v1's 10 disagreements ran 9 lenient to 1 strict.

What did not improve, and the requirement lists say exactly why. Across the 24
answers the completeness call listed **98 requirement items** — a median of 4
per answer, concrete and mostly well-chosen — and marked **exactly one** of
them `in_answer: false`. The per-item check is a near-constant yes. On q15 it
listed "receiving an OTP on your mobile" and "verify the micro-deposits sent
to your account" as requirements, which is precisely what the hand grade says
the answer omits, and then marked both as present in the answer. The
decomposition did not remove the leniency; it pushed it down one level of
structure, from a four-way label to a boolean per item, where it is now at
least visible. Listing what the question requires is a task this model can
do. Checking a list against a text it was also given is not.

One residual disagreement is the design working as specified rather than
failing: q20's answer claims the passages lack prepayment conditions that the
education loan passage states. Under this split that is a coverage failure,
not a faithfulness one, so v2 would call it `partially_correct` where the hand
grade says `wrong`. A carve-out routing "wrongly denies the passages cover X"
to `wrong` would have raised agreement, and would have been written after
seeing the grade it fixes, so it was not written.

Cost of the redesign: **41s median per answer against v1's 12.9s**, 1129s of
inference for 24 answers. Two calls, both producing longer output.

**Verdict: kappa 0.436 is better than chance-adjacent and still not good
enough to use.** The judge is not run over the 39 as a correctness measure,
and this is where the judge work stops — a third design tested against these
same 25 grades would be fitting a grader to a yardstick I have now read twice.
What the project needs next is not a better judge prompt but more ground
truth: a second hand-graded sample, drawn from the 14 answers never graded,
with v2 run on it unchanged. Until then the only correctness figures this
project can stand behind are the 25 hand grades.

## A labelling error the Phase 5 run exposed, and corrected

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

## Phase 7b — list structure in the extractor

The demo answered "how do i open a savings account?" wrongly. The source page
lists **three alternative ways** to open an account and then a "Required
Document" list of five; the answer merged the alternatives into one sequence
of steps and said the required documents "vary". The documents were in the
retrieved chunk. What was missing was any mark that it was a list:
`extract()` used `get_text(separator="\n")`, which puts every text fragment
on its own line, so "do any one of these" and "do all of these in order"
arrive looking identical. That distinction lived entirely in the `<ul>` the
extractor discarded.

Fixed in `extract()`: `<li>` gets `- `, `<ol>` items get `1. `, nested lists
indent two spaces, and an item's own inline fragments join onto one line
instead of splitting. Outside lists the renderer emits one line per text
fragment, which is exactly what `get_text(separator="\n")` did, so the
re-crawl moves list pages and leaves the rest alone — checked by diffing old
against new extraction on three pages (19, 0 and 40 added lines; every added
line a list item). Curation rules and the 4s delay unchanged. The raw HTML
was never saved, so this needed a full ~13-minute re-crawl, then `chunk.py`
and `embed.py`.

### Prediction, written before the eval run

Recorded here before `evaluate.py` was run on the rebuilt index, and
committed in its own commit so the order is in the history rather than in my
telling of it.

**recall@5 stays within noise of 0.957** — within one question either way, so
0.935 to 0.978. The reasoning: the change adds `- ` markers and joins inline
fragments inside list items, which shifts chunk boundaries slightly and
perturbs the embeddings of list-heavy chunks. MiniLM is not sensitive to a
bullet prefix, and no page gained or lost content. recall@1 is the more
fragile metric and could move by two or three questions in either direction,
because rank 1 turns on small score differences. MRR@5 within ±0.02.

The eval set itself is **frozen and untouched** — same 50 questions, same
acceptable URLs, same q46 correction. The index underneath it changed; that
is the whole experiment.

The stopping rule, also set in advance: **if recall@5 drops by more than two
questions, stop and report rather than continuing to the prompt change.**

### What the bank changed under us

The raw HTML was never saved, so "re-crawl" means re-fetching live pages, and
the site is not the site it was. Diffing all 154 pages against the first-crawl
corpus (kept as `data/pages.2026-11.snapshot.jsonl`) found 7 pages whose text
the new corpus lacks. Only one was the extractor; the rest the bank edited:

| page | what is gone | cause |
|---|---|---|
| `/currency` | 64 lines of rates | a live table, different every day |
| `/product/nabil-dhukka-bachat-khata` | its whole insurance-benefits block | the bank edited the page |
| `/product/nabil-gold-payroll-savings` | "Additional Benefits": GPA cover of NPR 10,00,000, 30-day waiting period | the bank edited the page |
| `/individual` | a Group Personal Accident promo block | the bank edited the page |
| `/grievance-handling` | the Deputy Grievance Handling Officer and a name | the bank edited the page |
| `/business`, `/nabilbank/products/individual-deposits` | nothing — a trailing space before a full stop (similarity 0.996) | my diff's false positive |

The bank has evidently pulled insurance-benefit content across several pages.

**Four of the 46 answerable questions have one of the edited pages in their
ground truth.** Whether each can still be answered from the new corpus:

| qid | question | verdict |
|---|---|---|
| q05 | do i need to keep money sitting in the account at all times | **still answerable.** The minimum-balance lines survive on the dhukka page: "Minimum Deposit: NPR 100,000" and "(Subject to lien maintenance of minimum balance)". |
| q31 | do i get free life cover with my savings | **still answerable, from the other acceptable page.** The dhukka *product* page lost its insurance block, but `insurance-benefits-of-nabil-dhukka-bachat-khata` — also in the ground truth — still states Personal Accident Insurance of NPR 1,000,000 for accidental death and permanent total disability, premium paid by the bank. |
| q39 | todays dollar buying rate at nabil | **still answerable in kind.** `/currency` still carries USD Cash Buy / Non Cash Buy; only the numbers moved, which is what a daily rate table does. |
| q45 | who do i complain to if the branch messes up | **still answerable.** The page still names a Grievance Handling Officer with a phone number; it lost the *Deputy* officer and a personal name. |

So no question lost its answer outright. The eval set is untouched, as it must
be — this is reported, not fixed.

### Result: recall@5 held exactly, recall@1 lost two questions

The index went from 743 chunks to 748. Both runs are the title-prepended
configuration, which is what is live.

| cut | n | recall@1 | recall@3 | recall@5 | MRR@5 |
|---|---:|---:|---:|---:|---:|
| all answerable — before | 46 | 0.739 | 0.891 | **0.957** | 0.823 |
| all answerable — after | 46 | 0.696 | 0.891 | **0.957** | 0.808 |
| excl. q05 q31 q39 q45 (edited pages) — before | 42 | 0.714 | 0.881 | 0.952 | 0.806 |
| excl. q05 q31 q39 q45 — after | 42 | 0.690 | 0.881 | 0.952 | 0.801 |
| excl. q31 alone — before | 45 | 0.733 | 0.889 | 0.956 | 0.819 |
| excl. q31 alone — after | 45 | 0.711 | 0.889 | 0.956 | 0.814 |

**The prediction held on all three counts.** recall@5 stayed at exactly 0.957,
inside the predicted 0.935-0.978; recall@1 moved two questions, inside the
predicted two or three; MRR@5 moved -0.016, inside the predicted ±0.02.
Excluding the questions the bank's edits touched changes nothing material —
the drop is the same size in every cut, so it is not an artefact of the site
changing.

recall@5 is unchanged but not static: **q10 lost its rank-4 hit and q23 gained
a rank-5 one.** They cancel.

The two recall@1 losses share one mechanism, and it is the extractor change,
not the bank's edits:

| qid | before | after |
|---|---|---|
| q13 "what things can i do on the smartbank app" | `/faqs` 0.5497 at rank 1 | `/individual` rose 0.5222 → **0.5903** and took rank 1; `/faqs` unchanged at 0.5497, now rank 2 |
| q31 "do i get free life cover with my savings" | `/faqs` 0.3742 at rank 1 | `/product/nabil-general-savings` rose to **0.3783**; `/faqs` unchanged at 0.3742, now rank 2 |

In both, the *acceptable* chunk is an FAQ pair, whose score did not move at all
— FAQ pairs bypass the crawler's extractor, so this change cannot touch them.
What moved is page chunks: bulleting a feature list makes it look much more
like "what can i do / what do i get" than the same text as bare lines did. The
change made page chunks better at exactly the questions whose ground truth is
an FAQ, and recall@1 is where that collision shows. Note also that
`/individual` plausibly *does* answer q13 — the same narrow-label question
already flagged for q23 and q27, and still not something to fix after seeing a
run.

### The answer that started this, before and after

Before — list structure discarded, so three alternatives read as one sequence
and a five-item list became "varies":

> To open a savings account at Nabil Bank, you need to visit your nearest
> branch, download and complete the application form, then submit it with the
> required documents. The required documents vary depending on the type of
> account.

After — same question, same model, same temperature, rebuilt index and the
three new rules:

> You can open a savings account by either:
>
> - Opening an account online (Click here)
> - Visiting your nearest Nabil Bank branch and contacting the Customer Service representative
> - Downloading the application form (Account Opening Form (individuals)) and submitting it along with the required documents at any branch.
>
> The required documents include:
> - Duly filled account opening form
> - Citizenship/Passport
> - Passport size photograph
> - National Identity Card
> - Foreign Currency (FCY) income source document (for FCY account) [https://www.nabilbank.com/product/nabil-general-savings]

One source, cited. Two changes are mixed together here — the extractor and the
prompt — so this is a demonstration that the bug is gone, not a measurement of
which fix did it. The 25 hand grades were made against the old index and old
prompt, so they no longer describe this pipeline; re-grading a fresh sample is
what would measure it.

## Demo failures, recorded separately from the eval set

[data/demo_failures.jsonl](data/demo_failures.jsonl) collects questions the
live demo got wrong, plus refusals that were right, with the diagnosis for
each. It is deliberately **not** the frozen eval set and nothing from it is
ever moved there: questions written after seeing a system's output cannot
measure that system. It is a bug list, kept in the same shape as the eval set
so a future, separately-frozen set could be drawn from the same material.

One line per question, with `verdict` (`wrong_refusal` / `correct_refusal`),
`expected_url`, what happened, the diagnosis, and `gate_was_at_fault`.

## Phase 7c — hybrid retrieval: BM25 + dense, fused with RRF

The SWIFT-code refusal (see [data/demo_failures.jsonl](data/demo_failures.jsonl))
was a retrieval failure, not a gate failure: the chunk holding
`SWIFT Code NARBNPKA` ranked **201 of 748** at cosine 0.4481, so the gate was
never shown it and refused correctly on the evidence it had. `SWIFT` and
`NARBNPKA` are rare literal tokens that 384 MiniLM dimensions carry almost
nothing for; the query's signal collapses onto "nabil bank", which matches any
page *about* the bank. Exact matching is trivially strong on precisely those
tokens, so: BM25 over the same text that gets embedded, fused with the dense
ranking by reciprocal rank fusion, k=60, untuned.

### Prediction, written before the code

Committed before `search.py` was touched.

| metric | dense-only now | predicted hybrid | range I will accept as "as predicted" |
|---|---:|---:|---|
| recall@1 | 0.696 (32/46) | 0.717 (33/46) | 31-34 questions, 0.674-0.739 |
| recall@3 | 0.891 (41/46) | 0.891 | 40-42 questions |
| recall@5 | 0.957 (44/46) | 0.957 (44/46) | 44 or 45; **not** below 44 |
| MRR@5 | 0.808 | 0.82 | 0.78-0.84 |

Reasoning, so a wrong prediction is diagnosable rather than just wrong:

- **recall@5 holds, and may gain one question.** The two current failures are
  q10 ("what papers to submit for a swipe machine signup", wants `/faqs` or
  `/service/pos`) and q27 ("sending money home to my nabil acount from
  overseas", wants `/faqs` or `/product/international-remittance`). BM25 has a
  plausible route to q10: "swipe" and "pos" are rare tokens and the POS
  service page should carry them. It has no route to q27 — the query never
  says "international", and "remittance" is in the domestic page too, which is
  what already beats it. So: q10 maybe, q27 no.
- **recall@1 improves slightly, if at all.** 33 of 46 ground-truth hits are
  FAQ pairs, and an FAQ pair is a question followed by its answer — it
  literally contains the asker's words, which is what BM25 rewards. That
  should pull FAQ chunks up, and recall@1 is where the current two losses sit
  (q13 and q31, both FAQ pairs overtaken by page chunks after the bulleting
  change). The opposing mechanism is real though: BM25 also rewards long
  keyword-dense page chunks, which is how I argued it would go the other way
  when proposing the fix. I am predicting the FAQ effect wins, narrowly, and
  flagging that I can see the argument both ways.
- **MRR@5 moves with recall@1**, so a point or two up.

**Will the SWIFT chunk reach the top 5? Predicted yes, at rank 2-4 — but it is
close, and here is the arithmetic.** RRF with k=60 scores a chunk
`Σ 1/(60 + rank)` across the two lists. `contactus#0` should be at or near
lexical rank 1, since `swift` is rare and `nabil`/`bank`/`code` are not:

    contactus#0     dense 201 -> 1/261 = 0.0038   lexical ~1 -> 1/61 = 0.0164   = 0.0202
    current dense 1 dense   1 -> 1/61  = 0.0164   lexical ~100 -> 1/160 = 0.0063 = 0.0226
    current dense 5 dense   5 -> 1/65  = 0.0154   lexical  ~200 -> 1/260 = 0.0038 = 0.0192

So it lands among the current top five rather than above them: in at rank
2-4, and a few places of lexical rank or a single well-matching dense chunk
could push it to 6th. Call it 70% confident. k=60 is deliberately not tuned —
a smaller k would reward lexical rank 1 far more and would obviously make this
query pass, which is exactly why it would stop being evidence.

**Added latency: under 5ms per query** (expected 1-3ms), on top of the 7-10ms
dense search, plus a one-off index build at startup predicted under 1 second.
BM25 scoring touches only the postings for the query's handful of tokens.

**Stopping rule, set in advance:** if hybrid loses more than one question at
recall@5, stop and report rather than continuing. And the SWIFT query is not
allowed to be tuned for — if it still fails under untuned RRF, that gets
reported as a failure.

### Result: hybrid failed the test, twice over. Not adopted.

Both runs on the same 748-chunk index, same frozen 46. The dense re-run
reproduced the step-3 numbers exactly, so the comparison is clean.

| mode | recall@1 | recall@3 | recall@5 | MRR@5 |
|---|---:|---:|---:|---:|
| dense | 32/46 **0.696** | 41/46 **0.891** | 44/46 **0.957** | **0.808** |
| hybrid (BM25 + RRF k=60) | 35/46 **0.761** | 39/46 **0.848** | 41/46 **0.891** | **0.811** |

**The stopping rule fired.** Hybrid loses three questions at recall@5, and the
rule allowed one. Work stopped there: the server was not restarted on hybrid
and nothing was tuned to recover it.

**And the fix does not fix the bug it was built for.** For "what is the swift
code of nabil bank", `contactus#0` — the chunk holding `SWIFT Code NARBNPKA` —
lands at **BM25 rank 11**, fused rank **35**. Still nowhere near the top 5.
The hybrid top five is instead led by two chunks of
`/service/terms-and-conditions-for-generative-ai-rfp`, which are BM25 ranks 1
and 2 because that page mentions SWIFT in its payment instructions and matches
more of the query's words. BM25 found "swift" and handed back the wrong
document.

#### Where the prediction was wrong, and how

| prediction | actual | verdict |
|---|---|---|
| recall@5 44 or 45, not below 44 | **41** | **wrong**, and outside the stopping rule |
| recall@1 31-34 questions | **35** | **wrong**, better than predicted |
| recall@3 40-42 | 39 | **wrong**, just outside |
| MRR@5 0.78-0.84 | 0.811 | right |
| q10 fixed, q27 not | **both fixed** (q10 None→1, q27 None→5) | half right |
| SWIFT chunk at BM25 rank ~1, fused rank 2-4 | **BM25 rank 11, fused 35** | **wrong on the mechanism, not just the outcome** |
| added latency under 5ms | **+0.9ms** | right |

The prediction got the *direction of the trade* right — recall@1 up, and I
named the FAQ-wording mechanism correctly: q13 and q31, the two FAQ pairs the
bulleting change had cost, both came back to rank 1. What it got wrong was the
size of the cost at recall@5, and the reason is the opposite argument I had
also written down and then bet against: BM25 rewards keyword overlap on
*common* banking words, not just rare ones.

| qid | dense | hybrid |
|---|---|---|
| q45 "who do i complain to if the branch messes up" | `/grievance-handling` at cosine 0.3236, **rank 1** | out of the top 5 entirely; replaced by `/faqs` chunks at cosine 0.1796-0.2350 that share words like "complain" and "branch" |
| q38 "what rate do savings accounts pay right now" | `/interest-rate` at 0.5105, **rank 2** | out; replaced by savings-product pages at 0.4480-0.5024 matching "savings" and "rate" lexically |

RRF at k=60 is what lets this happen. Ties share the best rank, so every
document with *zero* lexical overlap shares one worst rank — which means any
lexical match at all is a boost, however meaningless. A chunk sitting at dense
rank 1 with no keyword overlap gets 1/61 and nothing else; a mediocre chunk at
dense rank 30 with a common-word match gets 1/90 + 1/70 and overtakes it.
Rank fusion cannot tell a rare-token match from a stopword-ish one, because
it throws the scores away and keeps only the order.

And the SWIFT case shows the rare-token premise was too simple on its own
terms: `swift` is not unique to the contact page, and BM25's length
normalisation favours a long RFP chunk that repeats more of the query's words
over a short contact block that states the code once.

#### Latency

| | median per query | |
|---|---:|---|
| dense | 7.5ms | |
| hybrid | 8.4ms | **+0.9ms** |
| BM25 index build | 47ms, once at startup | 4,440-term vocabulary over 748 documents |

As predicted, and irrelevant either way next to a 12-second gate. Cost was
never the problem with this idea.

#### What is kept, and what the default is

`search.py` keeps both modes; the default is back to **dense**, because the
pre-registered rule said hybrid was not to be adopted on these numbers and a
demo should not quietly run the configuration that lost three questions.
`RETRIEVAL_MODE=hybrid` reproduces everything above.

The useful finding is not "hybrid is bad". It is that **this corpus's
ground truth is 33 FAQ pairs out of 46, and lexical matching helps find them
at rank 1 while hurting the long tail at rank 5.** A fusion that kept the
scores instead of only the ranks — or one that weighted a term by its IDF
before letting it move a document — would be a different experiment, with a
different pre-registration. The SWIFT question stays open in
[data/demo_failures.jsonl](data/demo_failures.jsonl) as an unfixed
`wrong_refusal`.

## Phase 7d — cross-encoder reranking

Hybrid retrieval failed because rank fusion throws the scores away and cannot
tell a rare-token match from a common-word one. A cross-encoder does the thing
fusion cannot: it reads the query and the passage *together* and scores that
pair. Two variants, both ending in a top 5 for the gate:

- **A** — dense top-40 → rerank → top 5
- **B** — dense top-20 ∪ BM25 top-20, deduped → rerank → top 5

`cross-encoder/ms-marco-MiniLM-L-6-v2`, on the CPU, scoring title + chunk —
the same string that gets embedded.

### The ceiling, measured before predicting

A reranker can only reorder what it is handed, so the candidate set caps it
absolutely. Measured first, and disclosed here because it is an input to the
predictions below rather than a result of the experiment:

| candidate set | contains an acceptable chunk |
|---|---:|
| dense top-5 (what ships today) | 44/46 — 0.957 |
| dense top-20 | **46/46 — 1.000** |
| dense top-40 | **46/46 — 1.000** |
| dense top-20 ∪ BM25 top-20 | **46/46 — 1.000** |

**Every one of the 46 questions already has an acceptable chunk in the dense
top 20.** Both variants therefore have a ceiling of 46/46, and the two
recall@5 failures (q10, q27) are *ranking* failures, not retrieval failures.
That reframes the whole phase: nothing needs to be found, only ordered.

### Prediction, written before the code

Committed before `search.py` was touched. Dense is the incumbent at
R@1 0.696, R@3 0.891, R@5 0.957, MRR@5 0.808.

| metric | A predicted | A accept range | B predicted | B accept range |
|---|---:|---|---:|---|
| recall@1 | 0.826 (38/46) | 37-40 | 0.826 (38/46) | 36-40 |
| recall@3 | 0.935 (43/46) | 42-44 | 0.935 (43/46) | 41-44 |
| recall@5 | 0.978 (45/46) | 44-46 | 0.978 (45/46) | 44-46 |
| MRR@5 | 0.88 | 0.86-0.90 | 0.87 | 0.85-0.90 |

Reasoning:

- **A big recall@1 gain is the whole point of a reranker**, and this corpus
  should suit one: 33 of the 46 ground-truth hits are FAQ pairs, which are a
  question followed by its answer, and query-passage relevance on exactly that
  shape is what MS MARCO training is.
- **recall@5 should go up by about one question**, not to 46/46. The ceiling
  is 46, but q10 and q27 are hard for a reason — q27's rival is the *domestic*
  remittance page for a query about sending money from overseas, which is a
  genuinely close call in meaning, not a keyword accident.
- **B should land within a question of A, slightly behind on precision.** The
  cross-encoder scores each pair independently, so lexical junk in the
  candidate set is mostly inert — but "mostly" is not "entirely", and B's
  extra candidates are by construction the keyword-dense page chunks that cost
  hybrid q38 and q45.

**Where does the SWIFT chunk land?**

- **Under A: it cannot be fixed, and this is arithmetic, not a forecast.**
  `contactus#0` is at dense rank **201**. It is not in the top 40, so it never
  reaches the reranker. Predicted rank: outside the top 5, with certainty.
  Variant A is being run knowing it cannot solve the bug that started this.
- **Under B: predicted rank 1** (60% confident), in the top 5 at 80%. Its
  BM25 rank is 11, so it does enter the candidate set via the lexical arm, and
  a cross-encoder reading "what is the swift code of nabil bank" against a
  passage containing the literal string `SWIFT Code NARBNPKA` is the case
  these models are best at. Its rival is the generative-AI RFP page, which
  mentions SWIFT in payment instructions — a pair-reader should prefer the
  contact page, where fusion could not.

**A risk worth naming in advance:** a better reranker can cause a *new* kind
of error. "i lost my debit card what do i do" is correctly refused today
partly because the retrieved passages are weak. If reranking surfaces the
card-deactivation pages more convincingly, the gate may decide they answer the
question and produce a confident answer to something the site does not cover.
Both variants will be checked for that, and recall@5 will not capture it.

**Latency: 400-900ms per query predicted** (point estimate ~600ms for A),
against 7.5ms dense — a 50-100x increase on retrieval, and still under 5% of
the ~12s gate. Reranker load predicted 1-3s at startup, ~250-400MB resident.

**Stopping rule:** a variant is rejected if it loses more than one question at
recall@5 against dense's 44/46 — that is, anything below 43. The SWIFT query
is not to be tuned for; if it fails under both variants that is the result.

### Result: both variants pass. recall@5 44 -> 45, and it cost a lot of latency

| mode | recall@1 | recall@3 | recall@5 | MRR@5 |
|---|---:|---:|---:|---:|
| dense (shipped) | 32/46 **0.696** | 41/46 **0.891** | 44/46 **0.957** | **0.808** |
| hybrid (rejected, 7c) | 35/46 0.761 | 39/46 0.848 | 41/46 0.891 | 0.811 |
| **rerank_a** | 34/46 **0.739** | 40/46 **0.870** | 45/46 **0.978** | **0.829** |
| **rerank_b** | 34/46 **0.739** | 40/46 **0.870** | 45/46 **0.978** | **0.830** |

Neither variant trips the stopping rule — both *gain* a question at recall@5,
the first thing in this project to do so. Both also lose a question at
recall@3. A and B are within one MRR point of each other.

#### The prediction was mostly wrong, and wrong in one direction

| prediction | A actual | B actual | verdict |
|---|---|---|---|
| recall@1 38/46, accept 37-40 (A) / 36-40 (B) | **34** | **34** | **wrong**, below both ranges |
| recall@3 43/46, accept 42-44 (A) / 41-44 (B) | **40** | **40** | **wrong**, below both ranges |
| recall@5 45/46, accept 44-46 | **45** | **45** | **right, exactly** |
| MRR@5 0.88 (A) / 0.87 (B) | **0.829** | **0.830** | **wrong**, below both ranges |
| q10 and q27 both reachable | both fixed | both fixed | right |
| SWIFT unreachable under A — arithmetic | not retrieved | — | right |
| SWIFT rank 1 under B, 60% / top 5, 80% | — | **rank 2** | top 5 right, rank 1 wrong |
| latency 400-900ms | **938ms** | **719ms** | B inside, A just outside |
| reranker may flip the lost-card abstention | did not | did not | risk named, did not fire |

I over-predicted the precision gain and got the recall gain exactly right. The
error has a single cause: I assumed "cross-encoders are strong at
query-passage relevance" would translate into pulling the *right* FAQ pair to
rank 1, and on this corpus it pulls a *topically plausible service page* to
rank 1 about as often. Five questions that dense answered at rank 1 moved to
rank 2 for exactly that reason, which is where the recall@1 and recall@3
shortfalls come from.

### Step 6 — what moved, and why

Taking **B** as the winner (identical eval metrics to A, plus it is the only
configuration that reaches the SWIFT chunk). 18 of 46 questions changed.

**The eight gains.** Seven are the reranker doing what it is for — reading the
pair instead of comparing vectors:

| qid | dense rank 1 | reranked rank 1 | what the pair-reader saw |
|---|---|---|---|
| q36 "if i repay my home loan early what do they charge" | `/product/auto-loan` | **`/product/housing-loan`** | dense matched "loan ... early repayment" on the wrong product; the cross-encoder read "home loan" and picked the housing page. Rank 5 → 1. |
| q10 "what papers to submit for a swipe machine signup" | `/content/required-documents-for-remittance-agent…` | **`/service/pos`** | dense matched "required documents" on a page about a different product entirely. None → 1. |
| q27 "sending money home ... from overseas" | `/product/domestic-remittance` | — | the *domestic* remittance page had out-ranked the international one; the gold FAQ came in at rank 2. None → 2. |
| q04, q13, q15, q31 | a product or service page | **the correct `/faqs` pair** | the FAQ pair states the fact; the page is merely about the topic. 2 → 1 each. |

**q21 is the one that justifies B over A.** "i missed my instalment what now"
is answered by an FAQ pair at **dense rank 660 of 748**, cosine **-0.0197** —
the dense index ranks it as actively dissimilar. It enters the candidate set
only through the BM25 arm, at lexical rank 20, the last slot that arm
provides, and the cross-encoder then puts it first. A cannot see this chunk at
any depth short of 660.

**The ten losses.** Five are rank 1 → 2, which the pipeline does not feel at
all — the gate is handed all five passages either way, so these cost MRR and
recall@1 and change nothing a customer sees:

| qid | dense rank 1 | reranked rank 1 |
|---|---|---|
| q24 "requirements for starting an acc on the website" | `/faqs` (gold) | `/service/nabil-electronic-payment-gateway-epg` |
| q28 "how long before i can start using a fresh acc" | `/faqs` (gold) | `/service/nabil-electronic-payment-gateway-epg` |
| q29 "why do banks need all my personal details" | `/faqs` (gold) | `/product/-nabilnet-internet-banking` |
| q35 "customer says payment went wrong…" | `/faqs` (gold) | `/service/nabil-qr-code` |
| q45 "who do i complain to if the branch messes up" | `/grievance-handling` (gold) | `/service/pos` |

The pattern is one thing, repeated: a service page whose *subject* matches the
question beats the FAQ pair that *answers* it. `/service/pos` outranking the
grievance page for a complaint question is the clearest case — POS merchant
pages discuss disputes, so the pair looks relevant, while the grievance page
is a block of phone numbers that does not read like prose about complaints.

Four more drop from rank 2 to rank 4 (q02, q08, q25, q38) — same mechanism,
still inside the top 5, still invisible to the gate.

**One genuine loss: q41 "can i rent a vault for my jewellery", rank 4 → out of
the top 5.** `/product/safe-deposit-locker` at cosine 0.3968 was displaced by
`calculator#1` at cosine 0.3534, which the cross-encoder promoted to rank 2.
That page is the only acceptable URL for the question, so this is a real
regression and the reason recall@5 reached 45 rather than 46. A reranker that
prefers a loan calculator to the safe-deposit-locker page for a question about
renting a vault is simply wrong, and no amount of candidate-set engineering
fixes that — it is the model's judgment.

### Step 4 — the demo-failure questions

| question | dense | rerank_a | rerank_b |
|---|---|---|---|
| "what is the swift code of nabil bank" | rank 201, never seen | **not in the candidate set** (dense rank 201 > 40) | **rank 2** — enters at BM25 rank 11, the cross-encoder lifts it over the RFP page that fusion had preferred |
| "i lost my debit card what do i do" | correctly refused | correctly refused | **correctly refused** |

Nothing was tuned for the SWIFT query. Under A it is unreachable by
construction; under B the cross-encoder does what rank fusion could not — it
read the query against `SWIFT Code NARBNPKA` and against the RFP page's
payment instructions, and preferred the contact page.

The pre-registered abstention risk did not fire. All three modes still refuse
the lost-card question, and the gate's reason got *sharper* under reranking:
"None of the passages directly address what to do if a debit card is lost.
They provide information about the cards but not the procedure for reporting."

### Step 5 — what it costs

| mode | median latency per query | vs dense |
|---|---:|---|
| dense | 9.3ms | — |
| hybrid | 13.4ms | +4ms |
| rerank_a | **938ms** | **~100x** |
| rerank_b | **719ms** | **~77x** |

B is faster than A despite the same nominal depth, because de-duplicating the
two arms usually leaves fewer than 40 unique candidates.

| reranker cost | |
|---|---|
| model | `cross-encoder/ms-marco-MiniLM-L-6-v2`, 22.7M parameters |
| load | **3.2s** cold from cache (the first ever load took 21.5s, which was the download) |
| peak RSS | torch alone 138MB → **235MB** with the model → **247MB** after scoring 40 pairs, so the model costs ~100MB and inference ~12MB |
| per 40 pairs | ~1.2s on CPU |

In context: ~0.7s of reranking against a ~12s gate and ~13s of generation is
**under 3% of what a customer waits for**, for +1 question at recall@5 and
+0.02 MRR. That is a real trade, not a free one, and it is the user's call —
**the server's mode was not changed.**

### Adopted: rerank_b is the default, with one known regression

`RETRIEVAL_MODE` now defaults to `rerank_b`. The reranker is warmed at server
startup alongside the embedder, so the demo's first question does not pay the
3.2s model load plus a cold first call.

**Known regression, carried knowingly: q41 "can i rent a vault for my
jewellery" no longer retrieves its answer at all.** Under dense,
`/product/safe-deposit-locker` was at rank 4 (cosine 0.3968). Under rerank_b
the cross-encoder promotes `calculator#1` (cosine 0.3534) to rank 2 and the
locker page falls outside the top 5. That page is the question's only
acceptable URL, so the gate is never shown the answer and will refuse — the
same failure shape as the SWIFT bug, now reintroduced on a different question
while fixing two others. It is the model's judgment, not a candidate-set
problem: the locker page is in the candidate set and the cross-encoder scored
it below a loan calculator.

Net effect of adopting, on the frozen 46: q10 and q27 answerable where they
were not, q41 unanswerable where it was, recall@5 44 → 45, recall@1 32 → 34,
recall@3 41 → 40, MRR@5 0.808 → 0.830, and ~710ms added to every question.

### The senior-citizen refusal: the hypothesis was wrong

Diagnosed before changing anything, and the proposed fix was **not** built,
because the thing it would add is already there.

**Titles are not hidden from the gate.** `format_passages()` has always
emitted a `title:` line above each passage's text, and it is the same function
the gate and the generator both use, so both have always seen the title. Here
is the literal first passage the gate received for this query:

```
[passage 1] source: https://www.nabilbank.com/product/nabil-premium-nari-bachat
title: Nabil Premium Nari Bachat Khata - Best Women's Savings Account
Loan: 50 % discount on Loan Processing fee
...
```

`text_for_embedding()` also prepends the title for the dense index *and* for
the reranker, so the title is present at all three stages — embedding,
reranking, and both prompts. There is nothing to add.

**The real cause is a vocabulary gap, and it is upstream of the gate.** The
gate never saw the page at all:

| chunk | dense rank | BM25 rank | cosine |
|---|---:|---:|---:|
| `product-nabil-jestha-bachat-khata#0` | 99 | 664 | 0.3269 |
| `product-nabil-jestha-bachat-khata#1` | 73 | 275 | 0.3448 |
| `product-nabil-jestha-bachat-khata#2` | **36** | 527 | 0.3852 |

`rerank_b`'s candidate set is dense top-20 ∪ BM25 top-20, so none of the three
is a candidate. The page body never contains "senior" and the title says
"**Sr** Citizen", so BM25 has no signal whatsoever — ranks 275 to 664 — and
the dense side only gets to rank 36 because the prepended title at least
mentions a citizen saving scheme. The query's top 5 is filled instead by pages
that *are* savings accounts with explicit eligibility prose: Nari Bachat (a
women's account), USD Elite, Gen-N.

**And a deeper candidate set does not fix it.** Probed with dense top-40 ∪
BM25 top-20 — 52 candidates, the jestha chunk among them — the cross-encoder
still ranks it outside the top 5. So this is a candidate-depth miss at 20
*and* a reranker judgment miss at 40. It is not in the top 5 under `dense`,
`rerank_a` or `rerank_b`.

Step 3 was conditional on the hypothesis holding, so no pre-registration was
written and no prompt was changed. The natural next experiment is corpus-side:
expand abbreviations in the indexed text so "Sr Citizen" also reads as "Senior
Citizen". That is a change to what gets embedded, it would need its own
pre-registration against the frozen 46, and it is not in this phase.

### Four more demo failures recorded

[data/demo_failures.jsonl](data/demo_failures.jsonl) now holds six entries. The
three new `wrong_answer` ones each have a different root cause, and only one is
new:

| question | source page | what went wrong | root cause |
|---|---|---|---|
| "can i buy an iphone on emi" | `/product/AppleBNPL` | merged the pre-approved and non-pre-approved procedures; blended working-day figures | the page has two parallel step lists under two headings, and the chunker split them so `#2` holds the "Non Pre Approved Customers" heading *and* a Step 4 line from the other list. The Phase 7b list markers restored item structure but not the heading-to-steps link across a chunk boundary. |
| "can i open an account without going to the bank" | `/product/video-kyc` | dropped that online accounts open **inactive** until documents are verified; cited `/faqs` for a claim from `/product/video-kyc` | the omission is the incompleteness pattern the hand grades found dominant. **The citation is a new failure class:** every check so far confirmed the model never cites a URL it was not given (0 of 39) — nobody checked whether it cites the *right* one of the URLs it was given. This is the first recorded case of a real, retrieved URL attached to a claim from a different passage. |
| "what time does the bank open" | `/content/business-hours` | said the 365-day counters apply generally; the page scopes them to named branches and caps them at Rs. 200K | the flattened table, predicted in Phase 1 and still unfixed. `content-business-hours#1` reads "except Teendhara 09:00 AM to 01:00 PM Teendhara Branch 01:00 PM to 04:00 PM Madesh Birgunj Bagmati Teendhara,Lalitpur Gandaki Pokhara…" — which hours belong to which branch is simply not recoverable. Phase 7b fixed lists, not tables. |

Two things fall out of this that are bigger than the three bugs:

- **Citation *precision* has never been measured.** Presence was: 95% of
  answered questions carry a real URL, and 0 of 39 cite an unretrieved one.
  Whether the URL attached to a claim is the passage the claim came from is a
  different question, and this project has no number for it.
- **Tables are now the largest known defect in the corpus.** Same root cause
  as q38's misattributed interest rate — the single error that all 25 hand
  grades and both judge designs agreed on.

A correction to this section as first written: I claimed "3 working days" was
not on the AppleBNPL page and might have come from a different passage. **It
is on the page** — `product-applebnpl#3`, "Step 5: ... within T+ 3 working
days!", in the non-pre-approved section, against "T+ 1 working days" in the
pre-approved one. So the EMI answer is a **within-page merge of the two
sections**, which is a cleaner and more damning finding than a cross-passage
blend: both numbers were right there, each attached to its own procedure.

The mistake was in my lookup, not my reasoning: the helper I searched with
printed only the *first* match per page, so `T+ 1` looked like the page's only
figure. A tool that shows one hit per document cannot answer "does this page
contain two different figures".

## Phase 7e — table structure in extraction

"what time does the bank open" was answered with 365-day counters presented as
general, when `/content/business-hours` scopes them to named branches. The
structure that said so was a Province/Branch/Hours table, and `extract()`
rendered it as a run of bare cells. Same root cause as q38's misattributed
interest rate — the one error all 25 hand grades and both judge designs agreed
on.

Two changes, and one piece of infrastructure that should have come first.

**Raw HTML is now saved** to `data/raw_html/` with an index of URL, file, byte
count and fetch time, and `python crawl.py --reextract` rebuilds
`pages.jsonl` from those bytes with no network access. Phase 7b and 7e each
cost a 13-minute re-crawl to change the extractor, and that is the smaller
problem: each re-crawl also silently picked up the bank's edits to live pages,
so an extractor experiment arrived mixed with a corpus change and had to be
separated by hand. From now on it can be separated by construction.

**Tables render one line per row**, cells joined with `" | "`, header row
first, on a sparse grid because a cell's column depends on rowspans opened
several rows earlier.

| | before | after |
|---|---|---|
| `/content/business-hours` | `Koshi` / `Dharan,Itahari, Damak, Birtamod` / `09:00 AM to 01:00 PM` / `Madesh` / … each on its own line | `Koshi \| Dharan,Itahari, Damak, Birtamod \| 09:00 AM to 01:00 PM` |
| `/interest-rate` | `Nabil Jestha Bachat Khata` / `2.75` on separate lines | `Nabil Jestha Bachat Khata \| 2.75` |

`rowspan` is expanded as specified — a spanning cell writes its text into every
row it covers, so each line stands alone. **`colspan` is handled differently
from the specification, deliberately:** it reserves the columns it covers but
writes its text once, in the first. Every rate on `/interest-rate` sits in a
`colspan=2` cell, so repeating sideways rendered
`Nabil General Savings Account | 2.75 | 2.75` — two figures where the page
shows one, in the corpus whose worst known bug is a misattributed rate.
Sideways repetition cannot add self-containment, because the value is already
on the line; reserving the column still keeps later cells under their own
headers.

### The corpus diff: nothing lost, for the first time

| | |
|---|---|
| pages | 154 → 154 |
| byte-identical | 137 |
| grew | 17 |
| shrank | **0** |
| text present before and missing after | **0 lines** |

Separated offline and exactly, which is the new infrastructure paying for
itself immediately: every line that the old corpus had was checked against
*this crawl's own saved HTML*, so "the extractor dropped it" and "the bank
deleted it" are distinguishable without re-fetching anything and without the
60-character prefix match that produced three false verdicts in Phase 7b. Both
counts came back zero — no extractor losses, and no bank edits during this
crawl either.

Biggest gains: `/content/business-hours` +776 chars, `/content/result` +544,
then the loan pages (+274 to +316 each — repayment and fee tables).
743 → 748 → **755 chunks**.

### Prediction, written before the eval run

Committed before `evaluate.py` touched the rebuilt index. Incumbent is
`rerank_b` at R@1 34/46 0.739, R@3 40/46 0.870, R@5 45/46 0.978, MRR@5 0.830.

| metric | predicted | accept range |
|---|---:|---|
| recall@1 | 0.761 (35/46) | 33-37 |
| recall@3 | 0.891 (41/46) | 39-43 |
| recall@5 | 0.978 (45/46) | 44-46 |
| MRR@5 | 0.84 | 0.80-0.87 |

Reasoning:

- **A small gain, not a large one.** Only 17 of 154 pages changed at all, and
  the frozen set's ground truth is 33 FAQ pairs out of 46 — FAQ pairs bypass
  the crawler's extractor entirely, so two thirds of the eval cannot move.
- **q38 should improve.** "what rate do savings accounts pay right now" sits
  at rank 4, and `/interest-rate` now states
  `Nabil General Savings Account | 2.75` as a single line instead of a product
  name and a number two lines apart. Predicted rank 1-2.
- **q40 "what time do branches shut on weekdays"** should hold or improve on
  the +776-char business-hours page.
- **The risk is chunk boundaries.** Table rows are long lines, and 17 pages
  re-chunked means passages shift under questions that were not about tables
  at all. That is how Phase 7b lost two questions at recall@1 while fixing
  what it aimed at, and it could happen again here.

**Stopping rule:** reject if recall@5 loses more than one question against the
current 45/46 — anything below 44.

### Result: the structure arrived, the question it was for got worse

| index | recall@1 | recall@3 | recall@5 | MRR@5 |
|---|---:|---:|---:|---:|
| 748 chunks, lists only | 34/46 0.739 | 40/46 0.870 | **45/46 0.978** | 0.830 |
| 755 chunks, + tables | 35/46 **0.761** | 40/46 0.870 | **44/46 0.957** | **0.836** |

Only two questions moved, and they moved in opposite directions. The stopping
rule allowed the loss of one question at recall@5; exactly one was lost, so
the rule does not reject this — barely.

| prediction | actual | verdict |
|---|---|---|
| recall@1 35/46, accept 33-37 | **35** | right, exactly |
| recall@3 41/46, accept 39-43 | 40 | right, inside |
| recall@5 45/46, accept 44-46 | **44** | inside the range, at its floor |
| MRR@5 0.84, accept 0.80-0.87 | 0.836 | right |
| **q38 improves to rank 1-2** | **rank 4 → outside the top 5** | **wrong, and backwards** |
| q40 holds or improves | held | right |
| risk: chunk boundaries move unrelated questions | did not happen | — |

**q38 is the question this phase existed to fix, and it regressed.** The
diagnosis is not the candidate set — all four `/interest-rate` chunks are
candidates, at dense ranks 7, 8, 10 and 12. The cross-encoder put them at
positions 6, 9, 12 and 23, below three `individual-deposits` chunks, an FAQ
pair and the NRN savings page. **A reranker that reads a question about rates
and prefers prose about deposits to the actual rate table is the whole
failure**, and making the table more structured moved it the wrong way: the
chunk is now a denser run of thirty product-and-rate pairs, which apparently
reads less like an answer than a paragraph about savings products does.

The gain, q45 "who do i complain to if the branch messes up", went 2 → 1 as
`/contactus` displaced `/service/pos` at rank 1 — a knock-on from re-chunking,
not a table effect.

### The finding that matters more: the chunker destroys the rows

The extractor's one-line-per-row output reaches `pages.jsonl` and **not the
model**. `chunk.py` splits paragraphs on blank lines, so an entire table is a
single paragraph; above `MAX_ATOM` (650 chars) with no sentence punctuation it
falls through to `hard_cut`, which does `text.split()` and rejoins with
spaces. Row newlines are deleted there.

| index | what the model actually sees |
|---|---|
| before | `SAVINGS DEPOSITS - NPR % PER ANNUM Nabil General Savings Account 2.75 Nabil Premium Nari Bachat Khata 2.75` |
| after | `SAVINGS DEPOSITS - NPR \| % PER ANNUM Nabil General Savings Account \| 2.75 Nabil Premium Nari Bachat Khata \| 2.75` |

So the phase delivered half of what it was built for: **cell boundaries are
visible, row boundaries are not.** The `" | "` is doing real work — a product
is now joined to its own rate rather than merely adjacent to a loose number —
which is the part that matters for misattribution. But "each line is
self-contained" is not what the model receives, and no amount of extractor
work changes that while `hard_cut` collapses whitespace. That is a `chunk.py`
change, and it needs its own pre-registration.

### Step 6 — the three questions, verbatim

**"what time does the bank open" — fixed.**

> The bank's normal business/transaction hours are from 09:00 AM to 04:00 PM,
> Monday to Friday. Extended banking hours are available from 01:00 PM to
> 04:00 PM on certain branches and days. For specific branch hours, you can
> refer to the detailed schedule provided in the passages.
> [https://www.nabilbank.com/content/business-hours]

The false general claim about 365-day counters is gone, and "on certain
branches and days" is the scoping the flattened table had destroyed. One
blemish: "refer to the detailed schedule provided in the passages" points the
customer at something they cannot see, and it brushes against the rule added
in Phase 7b about not deflecting when the passage carries the list.

**"what rate do savings accounts pay" — still wrong, and it now fails more
elaborately.**

> Nabil Bank's savings accounts pay the following interest rates:
> - Nabil General Savings: 2.75%
> - Nabil Premium Payroll Savings: 2.77%
> - Nabil Bachat Yojana: 3.01%
> - Nabil Lok Bachat Khata: 3.01%
> - Nabil Nari Bachat: 3.01%
> - Nabil Gold Savings Account: 2.80%
> - Nabil Dhukka Bachat Khata: 2.80%
> - Nabil Premium Remittance Savings Account: 3.80%
> - **Nabil Fixed Deposit (1 Year): 2.80% to 3.80%**
> - **Nabil Cumulative Fixed Deposit (1 Year): 2.80% to 3.80%**
>
> The USD Special Savings Account pays 3.15%
> [https://www.nabilbank.com/nabilbank/products/individual-deposits]. The
> Corporate and Employee Savings Accounts have a rate of 2.75%
> [https://www.nabilbank.com/nabilbank/products/employee-account-services].

`/interest-rate` was never retrieved, so the rebuilt table never reached the
model. The answer is assembled from `individual-deposits` prose instead — and
**it lists fixed deposits under a question about savings accounts**, which is
q38's original misattribution, unchanged, from a different page. A mechanical
adjacency check against the page it cites supports 4 of 9 product-rate pairs,
flags 4 where the product name appears but the rate is not near it, and finds
"Nabil Fixed Deposit (1 Year)" nowhere in either page. Adjacency is a weak
proxy and this needs hand checking rather than a verdict — but it is the
citation-precision gap recorded in the previous phase, showing up again on the
project's worst question.

**"is there a savings account for senior citizens" — still refused**, exactly
as diagnosed. Its cause is the "Sr Citizen" vocabulary gap, not tables;
nothing in this phase addressed it, and nothing in this phase should have.

### Where this leaves the decision

Reverting is cheap now and does not need a crawl: `data/pages_prelist_tables.jsonl`
holds the previous corpus, and with raw HTML saved, reverting `extract()` and
running `crawl.py --reextract` rebuilds either version offline. The trade as
measured: **+1 at recall@1, -1 at recall@5, +0.006 MRR, the business-hours
answer fixed, and the interest-rate question made worse.** The server is
running on the table index; say the word either way.

## Phase 7f — table-aware chunking

Phase 7e's row structure reached `pages.jsonl` and not the model: `hard_cut`
rejoined a table's lines with spaces, so the table change was never really
tested. `chunk.py` now segments each page into prose and table blocks, splits
tables only on row boundaries, repeats the header row and up to three lines of
heading in every table chunk, and never sends a table through `hard_cut`.

| | before | after |
|---|---|---|
| `/interest-rate` | 4 chunks; the savings table arrived as `SAVINGS DEPOSITS - NPR \| % PER ANNUM Nabil General Savings Account \| 2.75 Nabil Premium Nari…` on one line | 9 chunks; a single 787-char chunk holding the whole savings table, one product per line under `% PER ANNUM` |
| `/content/business-hours` | 4 chunks, rows run together | 5 chunks; the 365-day counter table gets its own chunk under its own label and header |

Two things the first version got wrong, both caught before measuring: taking
only *one* heading line stranded `B FIXED DEPOSIT-NPR` in a stub and left its
rows labelled only `Individual-Normal`; and the kind-preserving stub merge
produced 19-, 31- and 37-character chunks and fragmented `/interest-rate` into
17 pieces. Headings now carry up to three lines, and a prose chunk that holds
nothing but the carried headings is dropped as duplication.

All 137 table-free pages chunk byte-identically to the current index; exactly
the 17 pages with tables change.

### Prediction, written before the eval run

Incumbent is the 755-chunk index at R@1 35/46 0.761, R@3 40/46 0.870,
R@5 44/46 0.957, MRR@5 0.836.

| metric | predicted | accept range |
|---|---:|---|
| recall@1 | 0.761 (35/46) | 33-37 |
| recall@3 | 0.891 (41/46) | 39-42 |
| recall@5 | 0.978 (45/46) | 43-46 |
| MRR@5 | 0.845 | 0.80-0.88 |

**Will q38's `/interest-rate` chunk return to the top 5? Predicted yes, at
about 60% confidence** — deliberately not higher, because Phase 7e taught the
opposite lesson. The chunk is now unambiguously an answer to the question: 20
savings products each paired with a rate, under a `% PER ANNUM` header, with
no competing prose inside it. But the reason q38 regressed last time was that
the cross-encoder preferred `individual-deposits` *prose* to a dense table,
and this change makes the table denser and more purely tabular. The competitor
chunks are unchanged. If structure is what the reranker dislikes, this makes
it worse, not better; 60% is my honest split between "it is now obviously the
right passage" and "that is exactly what I thought last time".

**The named risk:** the loan pages gained tables too (`/product/housing-loan`,
`auto-loan`, `mortgage-loan`, `education-loan`, `nabil-dhukka-ghar-karja`,
each +274 to +316 chars in Phase 7e), so their chunk boundaries all move.
q36 "if i repay my home loan early what do they charge" currently sits at rank
1 and could lose it for reasons unrelated to tables — the same way Phase 7b
cost q13 and q31 their rank-1 positions.

**Stopping rule:** reject if recall@5 drops below 43/46.

### Result: the rows reached the model, and the reranker still refuses them

| index / mode | recall@1 | recall@3 | recall@5 | MRR@5 | q38 |
|---|---:|---:|---:|---:|:--:|
| 755, chunker flattens tables, rerank_b | 35/46 0.761 | 40/46 0.870 | 44/46 0.957 | 0.836 | — |
| **767, table-aware, rerank_b** | 36/46 **0.783** | 40/46 0.870 | 43/46 **0.935** | **0.841** | — |
| 767, table-aware, **dense** | 33/46 0.717 | **42/46 0.913** | **44/46 0.957** | 0.825 | **rank 2** |

| prediction | actual | verdict |
|---|---|---|
| recall@1 35/46, accept 33-37 | **36** | right, inside |
| recall@3 41/46, accept 39-42 | 40 | right, inside |
| recall@5 45/46, accept 43-46 | **43** | inside the range, at its floor — the stopping rule's exact boundary |
| MRR@5 0.845, accept 0.80-0.88 | 0.841 | right |
| **q38's `/interest-rate` chunk returns to the top 5 (60%)** | **still outside** | **wrong** |
| risk: loan-page re-chunking costs q36 its rank 1 | did not happen | — |

Two questions moved: q27 "sending money home from overseas" 2 → 1, and q02
"cost of getting a card swipe machine" 4 → out of the top 5 (its only
acceptable URL is `/faqs`, and the POS and card service pages re-ordered
around it). Neither involves a table. Both are chunk-boundary knock-ons of the
kind named in the pre-registration.

**The chunker fix worked exactly as designed, and it changed nothing for q38,
because the cross-encoder will not have the table.** `/interest-rate`'s savings
chunk is now in the candidate set, perfectly structured — 20 products each on
their own line under `% PER ANNUM` — and the reranker puts it at **position 6**,
one place outside the cut. The raw scores:

```
  +1.113  nabilbank-products-individual-deposits#7     <- prose about deposits
  -0.993  faqs#fe70474f-...
  -2.071  product-nabil-nrn-savings-account#0
  -2.383  nabilbank-products-individual-deposits#8
  -2.396  nabilbank-products-individual-deposits#0
  -2.503  interest-rate#0                              <- the savings rate table
```

A 3.6-logit gap between prose about deposits and the table that actually
answers the question. This is the Phase 7e finding confirmed with numbers
rather than inferred from a rank: `ms-marco-MiniLM-L-6-v2` does not regard a
rate table as an answer, and making the table cleaner moved it no closer. My
60% was a coin-flip between "it is now obviously right" and "that is what I
thought last time", and the second one won again.

**The sharper result is what the same index does without the reranker.** Under
plain dense retrieval q38 hits at **rank 2** (`interest-rate#3` sits at dense
rank 2); under hybrid, rank 3; under both reranker modes, nowhere. The
reranker is now the only component standing between this pipeline and the
correct rate table — and on the frozen set it is a real trade, not a mistake:
rerank_b is better at recall@1 (36 vs 33) and MRR (0.841 vs 0.825), dense is
better at recall@3 (42 vs 40), recall@5 (44 vs 43) and answers the project's
worst question. **Which default is right is now a live question rather than a
settled one, and it is the user's call.**

### Step 4 — every rate pair checked by exact row lookup

Asked on the 767-chunk index under `rerank_b`:

> Nabil Bank's savings accounts pay the following interest rates:
> - Nabil General Savings: 2.75%
> - Nabil Premium Payroll Savings: 2.77%
> - Nabil Bachat Yojana: 3.15%
> - Nabil Lok Bachat Khata: 3.01%
> - Nabil Nari Bachat: 3.01%
>
> The USD Special Savings Account has a different rate, but it is targeted
> towards individuals with foreign currency income sources.
> [https://www.nabilbank.com/product/nabil-usd-special-savings-account]

**The five retrieved passages contain zero table rows.** `/interest-rate` was
never retrieved, so the rebuilt table played no part in this answer. Exact
lookup of each pair, against the retrieved passages and against the
authoritative table:

| claim | row in the retrieved passages | row in `/interest-rate` |
|---|---|---|
| General Savings 2.75% | none — but the prose reads `Nabil General Savings Interest Rate 2.75` | `Nabil General Savings Account \| 2.75` ✓ |
| Premium Payroll Savings 2.77% | none — prose reads `Nabil Premium Payroll Savings Interest Rate 2.77` | `Nabil Premium Payroll Savings Account \| 2.77` ✓ |
| Bachat Yojana 3.15% | none — prose reads `Nabil Bachat Yojana Interest Rate 3.15` | **no row with this product name** |
| Lok Bachat Khata 3.01% | none — prose reads `Nabil Lok Bachat Khata Interest Rate 3.01` | **no row with this product name** |
| Nari Bachat 3.01% | none — prose reads `Nabil Nari Bachat Interest Rate 3.01` | **no row; the table has `Nabil Premium Nari Bachat Khata \| 2.75`** |

**Every pair is verbatim-supported by the passage the model was given**, in the
form "<product> Interest Rate <number>" on the `individual-deposits` product
cards. That is a real improvement on the previous run, which listed fixed
deposits under a savings question. No misattribution, no invented number.

Two findings that are not the model's fault:

- **The bank's own pages disagree.** `individual-deposits` advertises
  "Nabil Nari Bachat Interest Rate 3.01" while `/interest-rate` lists
  "Nabil Premium Nari Bachat Khata | 2.75". Either these are different
  products with confusingly similar names, or the two pages contradict each
  other. A reader of either page alone would answer differently, and the
  retrieval system cannot resolve it.
- **Three of the five products are absent from the rate table entirely**, so
  the "authoritative" page is not a superset of the product cards. Fixing the
  table did not make it the single source of truth, because it is not one.

The answer's own failure is citation: **none of the five pairs carries a URL.**
Only the USD sentence is cited. The Phase 6d rule requires a source per
factual claim, and five rate claims went out with none.

### Step 5 — the "never mention the passages" rule, and it failed

**"can i get a loan against my gold" — clean.**

> Yes, you can get a loan against your gold through Nabil Instant Gold Loan.
> This loan allows you to receive funds within 1 hour of loan approval and
> requires minimal paperwork. The loan offers up to 70% financing of the
> gold's fair market value and comes with a competitive interest rate. You
> will need to provide citizenship copies, photos, and the gold to be pledged
> as collateral. [https://www.nabilbank.com/product/nabil-instant-gold-loan]

**"what time does the bank open" — still says it.**

> The bank opens from 09:00 AM to 4:00 PM on Monday to Friday at most
> branches. Some branches have extended hours until 01:00 PM, and there are
> evening counter services from 04:30 PM to 05:30 PM on weekdays at certain
> branches. **For specific branch hours, refer to the detailed schedule
> provided in the passages.**

The rule quoted that sentence verbatim as the one example not to write, and
the model wrote it anyway — the same words, in the same answer, one run later.
One of two answers violated a prohibition that named the exact string.

A hypothesis worth stating and not acting on yet: quoting the forbidden
sentence **in** the prompt may make it more available, not less. The phrase is
now in the context window as fluent text about this very question. Testing
that means a second prompt revision measured the same way, and the rule in
this project is one principled change, one measurement, no iterating against a
single observation.

**What did improve in that answer, and it is this phase's clearest win:**
"evening counter services from 04:30 PM to 05:30 PM on weekdays at certain
branches" is exactly right — `/content/business-hours` has an Evening Counter
table reading `Koshi | Biratnagar, Birtamode(BNC) | 04:30 PM to 05:30 PM
(Monday to Friday)` and five more rows. That table was unreadable before this
phase. Its scoping to "certain branches" is correct too.

Still wrong in it: "Some branches have extended hours until 01:00 PM" inverts
the page — those rows are *holiday counter* hours, and a 1pm close is shorter
than the 4pm standard, not extended. And "at most branches" is an
extrapolation the page does not make.

So the table work is visibly reaching answers even where the retrieval metrics
cannot see it, and the remaining errors have moved from "invents a figure" to
"mislabels a column".

## Retrieval trade-off, and why it is frozen here

Retrieval is frozen at `rerank_b` — dense top-20 ∪ BM25 top-20, deduped,
reordered by `cross-encoder/ms-marco-MiniLM-L-6-v2`, top 5 to the gate. Not
because it is the best configuration, but because **this eval set cannot tell
the options apart.**

Both modes, same 767-chunk index, same frozen 46:

| mode | recall@1 | recall@3 | recall@5 | MRR@5 | latency |
|---|---:|---:|---:|---:|---:|
| dense | 33/46 0.717 | **42/46 0.913** | **44/46 0.957** | 0.825 | **~9ms** |
| rerank_b | **36/46 0.783** | 40/46 0.870 | 43/46 0.935 | **0.841** | ~719ms |

Every difference is one to three questions out of 46. A single question is
2.2 percentage points; the gap at recall@5 is one question. **With n=46 these
two are not distinguishable**, and choosing between them on these numbers
would be fitting a retrieval stack to 46 strings. The same was true of the
last four changes, each of which moved recall@5 by exactly ±1.

### The three questions that flip, and why

| question | dense | rerank_b | what the chunk's position shows |
|---|---|---|---|
| "what is the swift code of nabil bank" | **missed** | **rank 2** | `contactus#0` is at dense rank **200** of 767 and BM25 rank 13. Dense cannot reach it at any plausible depth; the lexical arm nominates it and the cross-encoder confirms it. |
| q21 "i missed my instalment what now" | **missed** | **rank 1** | its FAQ pair is at dense rank **674 of 767** — the dense index scores it as all but unrelated — and BM25 rank 20, the last slot that arm provides. |
| q38 "what rate do savings accounts pay right now" | **rank 2** | **missed** | `interest-rate#3` is at dense rank 2. The reranker demotes the whole rate table: `interest-rate#0` scores **−2.503** against **+1.113** for `individual-deposits` prose, landing at position 6, one place outside the cut. |

**The reason is one property of the reranker: `ms-marco-MiniLM-L-6-v2`
prefers prose to tables.** MS MARCO is web passages and natural-language
answers; a column of `product | rate` rows is not what it was trained to call
relevant. Phases 7e and 7f both made the rate table cleaner and more
structured, and both times the reranker liked it *less*, with the raw scores
above as the evidence. That is the cost side of this choice, and it falls on
exactly the question this project has failed most often.

### Why rerank_b anyway

**It reaches answers dense cannot reach at all.** Dense rank 200 and dense
rank 674 are not near-misses that a larger `k` would fix; they are chunks the
embedding model has placed nowhere near the query. The lexical arm nominates
them and the cross-encoder adjudicates. What dense loses by comparison — q38 —
is a chunk sitting at dense rank 2, which means it is *recoverable*: a
reranker that handled tables, or a rule that exempted them, would get it back.
Recovering a chunk from rank 674 requires the lexical arm.

So the asymmetry decided it, not the scoreboard: rerank_b's failure is one
the pipeline could plausibly fix later, dense's failures are structural.

**What would actually settle this is more ground truth, not more tuning.** 46
questions, 4 unanswerable, 33 of the 46 answerable resolving to FAQ pairs. A
set several times larger, with more table-answered and more lexically-keyed
questions, would separate these two in a way this one cannot. Until then
retrieval stays where it is, and the remaining work is in answers, not
ranking.

### A positive instruction worked where a prohibition did not

The prohibition quoted the forbidden sentence verbatim and the model wrote
that exact sentence anyway. It was replaced by an instruction that never names
the thing to avoid:

> Write as if speaking directly to a bank customer who cannot see your
> sources. Give the information itself, and put a citation after each fact.

**0 of 6 answers mention passages, context or sources-as-text**, against 1 of
2 under the prohibition.

Read that with the caveat it deserves: at temperature 0 the three runs of each
question returned **byte-identical** text, so this is two observations
repeated three times, not six independent samples. The repetition confirms
determinism, which was worth confirming, and adds nothing statistically.

Worth noting about why the prohibition may have failed: the word "passage"
appears **13 times in `ANSWER_SYSTEM`** and 8 times in the gate's prompt, and
every passage block begins literally `[passage 1]`. The grounding instructions
cannot avoid the word — they are about the passages. Adding a rule against
saying it put the string in the context one more time, in a sentence about
this exact question. The positive version leaves the grounding language alone
and simply describes the audience.

Both answers are also factually clean, checked against the pages they cite.
The gold-loan answer's claims — disbursement within 1 hour, up to 70% of fair
market value, free insurance, minimal paperwork, citizenship copy, photo, gold
as collateral — all appear on `/product/nabil-instant-gold-loan`. And the
business-hours answer now gets a label right that it got backwards last time:
"For extended hours, some branches offer services from 04:30 PM to 05:30 PM"
matches the page's own heading, "Evening Counter/Extended Banking Service
Hours". The previous run had called a 1pm holiday-counter close "extended
hours".

Two blemishes remain, both small and both recorded rather than fixed:

- The deflection survived in customer-facing form: "You can check the specific
  hours for your nearest branch based on its location" tells the customer
  nothing and no longer points at anything invisible. It is vaguer than it
  should be, given the page lists every branch by province.
- A new citation format appeared: `[source: https://…]` instead of
  `[https://…]`. The API still extracts the URL, but the page's renderer looks
  for a bracketed URL and will show that one as literal text rather than a
  numbered link.

## Hand grades, round 2 — the current correctness numbers

**18 of 25 correct, 5 partial, 2 wrong** on the current pipeline
(`qwen2.5:7b`, `rerank_b`, 767 chunks), against 14/8/3 in round 1.

Under the strict reading, where an answered item citing no page at all cannot
count as fully correct however true it is: **17 correct, 6 partial, 2 wrong**.
One item is capped — q40, whose only citation is the string "passage 3".

*Grades are mine; some reasons were drafted with AI assistance.*

The difference between the rounds is **not** statistically distinguishable from
noise at n=25 (9 better, 5 worse, p = 0.424), and the rubric changed between
them. Details below.

## Hand grades, round 2: paired against round 1

The same 25 questions, hand-graded again on the current pipeline. Round 1 was
graded on the 743-chunk index with dense retrieval and the pre-Phase-7b
prompt; round 2 on 767 chunks with `rerank_b` and every prompt rule added
since.

| qid | round 1 | round 2 | what changed |
|---|---|---|---|
| q02 | partial | **correct** | now a **refusal**. `rerank_b` changed the passage set and the gate declined rather than answering partially; graded correct for not inventing a machine price |
| q06 | partial | **correct** | the answer now states the Rs. 15,000 interest threshold and the nil-balance closure rule — the Phase 7b "give the list in full, never summarise as varies" rule |
| q09 | partial | **correct** | now a **refusal**, same mechanism as q02 |
| q13 | partial | **correct** | `rerank_b` pulls the correct FAQ pair to rank 1 (measured in Phase 7d: q13 went 2 → 1) |
| q14 | partial | **correct** | same: the FAQ pair carrying the Viber steps reaches rank 1 |
| q15 | partial | **correct** | same (Phase 7d measured q15 at 2 → 1) |
| q20 | wrong | **partial** | the false "other loan types aren't covered" claim is gone; the support now comes from a retrieved but **uncited** FAQ |
| q35 | wrong | **partial** | `rerank_b` surfaced a QR dispute passage carrying the 2-3 working-day detail; the answer still cites the wrong page for it |
| q38 | wrong | **correct** | the fixed-deposit-rates-as-savings-rates misattribution is gone; each product is now paired with its own rate. **Not** from the rebuilt rate table — `/interest-rate` was still not retrieved; the rates come from `individual-deposits` product cards |
| q01 | correct | partial | `rerank_b` brought POS card-transaction passages into the set and the answer mixed them into a QR setup-cost question — a scope error the Phase 7b "answer only what was asked" rule did not prevent |
| q05 | partial | **wrong** | a generation regression: the answer now confuses the minimum-balance and interest rules. Also affected by the rubric change below |
| q17 | correct | partial | **the rubric, not the pipeline.** Round 1 said "NPR 100,000 maximum and 1-30-day tenure match exactly"; round 2 accepts the same facts and marks it partial for omitting the individually-assessed limit, which round 2's definition of correct requires |
| q25 | partial | **wrong** | the answer now generalises a Sahuliyat Khata restriction to all of Nabil's services — a new overreach, plausibly from a passage `rerank_b` introduced |
| q36 | correct | partial | the answer lost the separate 0.75% fixed-rate prepayment fee that round 1 explicitly credited it with. Most likely the loan-page table re-chunking in Phases 7e/7f splitting that fee table — inferred, not proven |

### Counts

| | correct | partial | wrong |
|---|---:|---:|---:|
| round 1 (old labels mapped: `unsupported` → wrong) | 14 | 8 | 3 |
| **round 2, lenient (grades as written)** | **18** | **5** | **2** |
| round 2, strict (answered item citing nothing capped) | 17 | 6 | 2 |
| round 2, strict as named (q09, q40, q02 all capped) | 15 | 8 | 2 |

### Is this distinguishable from noise? No.

14 of 25 items changed grade: **9 better, 5 worse**. An exact sign test on the
14 discordant pairs gives **two-sided p = 0.424**. At n=25 that is
indistinguishable from a coin landing 9-5, and it would need to be about 12-2
before the direction meant anything at this sample size.

Three further reasons to take the apparent improvement as unproven:

- **The rubric changed between rounds.** Round 1 used four labels with
  `unsupported` separate; round 2 uses three, folds `unsupported` into
  `wrong`, and adds an explicit clause to `correct` — "no condition that
  changes what the customer should do is missing". **q17 is the proof**: the
  same facts, praised as an exact match in round 1, are partial in round 2.
  At least one of the five regressions is the ruler moving, not the thing
  being measured.
- **Two of the gains are refusals.** q02 and q09 scored better by declining to
  answer. That is the right behaviour and it is also not the same achievement
  as answering well, so a "correct" count that mixes them with answered
  questions overstates how much the answers improved.
- **Both rounds are one grader on 25 items drawn to measure judge agreement**,
  deliberately fee-weighted, not a representative sample of the 39 answerable
  questions. These counts describe this sample, not the pipeline.

What the comparison does show, without needing significance, is *which* errors
moved: three of the four worst round-1 failures (q20, q35, q38) are no longer
wrong, and the two new `wrong` grades (q05, q25) are both the model
overreaching past what a cited page says — a different failure shape from
round 1's dominant "incomplete but accurate".

## Citation audit of the 23 answered items

Counted from the round-2 grades and the sheet's own citation data. **Report
only; nothing here is fixed.**

| failure | items | count | share of 23 |
|---|---|---:|---:|
| cites no page at all | q40 | 1 | 4% |
| cites a page that does not contain the claim | q20, q25, q35 | 3 | 13% |
| **either** | | **4** | **17%** |
| borderline: cited page supports the facts but they do not answer the question asked | q01, q05 | 2 | 9% |
| **either, counting borderline** | | **6** | **26%** |

The three clear misattributions are the grader's own words:

- **q20** — "the cited education-loan passage does not support the answer to
  this question"; the support is in a retrieved but **uncited** FAQ.
- **q35** — "the cited contact details relate to Convera payments, not general
  payment disputes"; the 2-3 working-day detail is in an uncited QR passage.
- **q25** — "the cited passage does not say non-Nepalese people cannot bank
  with Nabil."

q20 and q35 share one shape: **the right passage was retrieved and the answer
cited a different one.** That is the gap recorded in Phase 7e and still
unmeasured until now — citation *presence* was 95%, and citation *precision*
is what these two miss.

### Two things this audit turned up that were not asked for

**The passage-number citation bug has regressed.** Phase 6d banned citing "[passage 1]"
because a customer cannot follow it, and 2 of 23 answers do it again:

- q40: `the standard closing time for most branches from Monday to Friday [source: passage 3]` — this is why q40 has zero URLs and why the strict rule caps it
- q19: `According to passage 4 [https://www.nabilbank.com/...]`

**And the "speak to the customer" rule holds far less well than I reported.**
I measured 0 of 6 on two probe questions and called it a win. Across the 25
answers in this sheet, produced by the same pipeline with the same prompt,
**5 of 23 mention passages, the context, or the provided information**: q06,
q19, q36, q38, q40. That is 22%, not 0%.

The two probe questions were not a sample. Both happened to be questions the
model answers from a single clean passage, and at temperature 0 I ran each
three times and got byte-identical text, which I reported as a determinism
check but which also meant the three runs could not surface what one run
missed. A 23-item check was available the whole time and I did not run it.

## Phase 7g — citations by passage number

Asking a 7B model to copy a full URL after every fact has produced, on the
25-item sheet: 1 answer citing nothing, 3 citing a page that does not contain
the claim, 5 mentioning "passages" in prose, and 2 regressing to the
`[passage 3]` form that Phase 6d banned. The model keeps reaching for passage
numbers because that is what it is actually looking at.

So the format changes to meet it there: **the model cites `[2]`, and the code
maps `[2]` to the second retrieved passage's URL.** Instructions about writing
URLs come out of the prompt. The variants it already produces —
`[source: passage 3]`, `According to passage 4` — are mapped mechanically to
the same thing. A number outside 1..5 is **flagged in the response, never
resolved to an invented URL**.

### Prediction, written before the code

Measured on the same 25 sheet questions, same gate, same retrieval.

| | current | predicted | accept range |
|---|---:|---:|---|
| (a) answers with zero citations | 1 | **0** | 0-2 |
| (b) answers with "passage"/"context" in the visible prose after mapping | 5 | **2** | 0-4 |
| (c) answers containing an out-of-range citation number | unknown | **1** | 0-3 |

Reasoning:

- **(a) should go to zero or near it.** Emitting `[2]` is far less work than
  copying a 60-character URL exactly, and the one current failure (q40) is a
  model that *tried* to cite by number and produced `[source: passage 3]`,
  which the new mapping resolves rather than discards.
- **(b) will fall but not to zero, and the mapping is doing most of the work.**
  Two of the five current cases are citation variants that get rewritten
  (`[source: passage 3]`, `According to passage 4`). The other three are
  hedges — "the passages do not specify which type", "not specified in the
  passage", "as of the information provided in the passages" — and nothing in
  this change targets a hedge. There is also a real risk in the other
  direction: a prompt that now *asks* for passage numbers licenses the word,
  so the model may use it more freely in prose. 2 is the midpoint of those two
  pressures.
- **(c) is the new failure this format invents.** Nothing stops a model
  writing `[6]` when it was given five passages, and it has no way to know the
  count except by looking. One answer in 25 is my guess, and the flag exists
  because the alternative — resolving `[6]` to whatever happens to be in
  slot 6, or dropping it silently — would turn a visible error into an
  invisible one.

Not predicted and worth watching: whether citation *precision* changes.
Pointing at "passage 2" is a different cognitive act from recalling a URL, and
the three misattributions in round 2 (q20, q25, q35) are cases where the right
passage was retrieved and the wrong one credited. This change could help that
or do nothing for it; there is no hand grading in this round to tell, and
re-grading is explicitly not part of it.

### Result: all three predictions held

Same 25 questions, same gate, same retrieval, only the citation format
changed. 23 answered, 2 refused — identical to the previous run, as it should
be, since nothing upstream of generation moved.

| | before | predicted | accept | **actual** |
|---|---:|---:|---|---:|
| (a) answers with zero citations | 1 | 0 | 0-2 | **0** |
| (b) answers with "passage"/"context" in the prose | 5 | 2 | 0-4 | **1** |
| (c) answers with an out-of-range citation number | unknown | 1 | 0-3 | **0** |

**78 citation markers across 23 answers**, a median of 2 distinct passages
cited per answer, every one of them resolving to a retrieved URL. No answer
cited nothing, and no number pointed outside the five passages it was given.

The single remaining (b) case is q01, and it is the hedge category the
prediction named as the part this change does not touch:

> …2.00% for US Domestic, and 3.00% for US International [2]. **The passages
> do not provide** specific details on the…

That is not a citation. It is the model describing its own inputs mid-answer,
which the "speak to the customer" rule asks it not to do and which a citation
format cannot fix.

**The variant mapping never fired.** All 23 answers wrote `[n]` directly, so
the machinery for `[source: passage 3]` and "According to passage 4" went
unused. It was built from what the model produced under the *old* prompt;
asked plainly for a number, it gives a number. The code stays as a guard
against the regression rather than as something currently earning its place,
and that is worth saying rather than implying the normaliser did the work.

What this does **not** show is better citation *precision*. The three
misattributions in round 2 (q20, q25, q35) were cases where the right passage
was retrieved and the wrong one credited, and pointing at "[2]" instead of a
URL does nothing about picking the wrong 2. There is no hand grading in this
round, so that number is unchanged at 3 of 23 until somebody re-grades.

## Where the numbers come from, and what that cannot catch

`numeric_trace.py`, run offline over the 23 answered v2 items — the answers
the hand grading was done on, before the citation redesign. For every figure:
is it in a passage the answer **cited**, only in another **retrieved**
passage, or in **none**?

| | numbers | share |
|---|---:|---:|
| in a cited passage | 26 | 76.5% |
| only in another retrieved passage | 8 | 23.5% |
| **in no passage at all** | **0** | **0%** |

**Nothing is fabricated.** Every one of the 34 figures traces to something the
model was shown. That matches the Phase 6d finding (45/45 numeric tokens
present) and extends it: it now also holds for *which* passage, not just
whether the number existed somewhere.

### Does "number in no passage" catch the two wrong answers? No.

| hand-graded wrong | flagged | why not |
|---|---|---|
| q05 | no | the figures (Rs. 500, Rs. 15,000) are real and in the cited passage. The error is which rule they attach to — minimum balance versus interest eligibility |
| q25 | no | the answer contains **no numbers at all**. Its error is generalising a Sahuliyat Khata restriction to all of Nabil's services |

Zero detections, zero false alarms. The checker measures something real and
has no power over the failures this grading round actually found, because
neither is an invented figure. **The remaining errors are about attribution
and scope, not arithmetic** — which is the same conclusion the hand grades
reached from the other direction.

### The signal that does work: "retrieved but not cited"

The 8 numbers in that middle category are not spread across the set. They sit
in exactly two answers, and both are the citation failures:

| qid | grade | numbers only in an uncited passage |
|---|---|---|
| q35 | partial | 2, 3 — the "2-3 working days" dispute detail, which is in a retrieved QR passage the answer did not cite |
| q40 | correct | 4, 00, 4, 30, 5, 30 — the branch hours, from a passage the answer credited as "passage 3" and therefore cited nowhere |

So **"this figure is in a passage you retrieved but did not cite" flags 2 of
the 3 citation problems**, where "no passage at all" flags none. It misses
q20 and q25 because neither contains a number. If any of this gets wired in
later, that is the signal to wire — and it is a flag for a human, not a
blocker, since q40 was graded correct.

Two limits worth recording before anyone trusts it. The tokenizer splits
`04:30` into `4` and `30`, so times inflate the count and read oddly. And a
number appearing in a passage does not mean the passage *supports the claim*
— `2.75` appears beside a dozen products, and this checker cannot tell which
one the answer meant. It is provenance, not verification.

### Two bugs in the checker, both found by disagreeing with a hand check

Recorded because the first version produced confident, wrong output:

- It reported **7 of q14's step numbers and 2 citation numbers** as figures
  with no source. List numbering and citations are not claims; the fix routes
  the answer through `normalise_citations()` and strips enumerations first.
- Worse, its enumeration pattern matched `2.` at the start of a line holding
  `2.75` and **ate the integer part of every line-leading decimal**. In this
  corpus rates sit on their own line (`Interest Rate\n2.75`), so it hid five
  real figures on q38 and reported them as unsourced — the exact opposite of
  the truth, since all five are in the cited passage. It was caught only
  because a hand verification of q38 earlier in this project said otherwise.

## Known issues

### ~~Lists separated from their heading or sub-steps at a chunk boundary~~ — fixed in Phase 7h

The chunker protects tables (Phase 7f) and the extractor preserves list markup
(Phase 7b), but **nothing keeps a list with the heading that introduces it, or
with its own nested sub-steps.** Two recorded failures share this cause:

| answer | what broke |
|---|---|
| "how do i open a savings account?" | `product-nabil-general-savings#1` ends at `Download application form ( Account Opening Form (individuals) .` The sub-steps — "After you download the form, follow these steps", "Print and complete the application form", "Submit the form and the required documents at any of our branches" — are in `#2`. The answer wrote "follow the steps provided [1]" and **[1] contains no steps.** `#2` was retrieved as passage 3 and never cited. |
| "can i buy an iphone on emi" | `/product/AppleBNPL` has two parallel step lists, "Pre Approved Customers" and "Non Pre Approved Customers". `product-applebnpl#2` holds the second heading *and* a Step 4 line belonging to the first list, so the answer merged the two procedures and blended `T+ 1` with `T+ 3 working days`. |

The shape is the same in both: a reader of one chunk cannot tell which heading
a step belongs to, or that more steps follow. `extract()` emits the structure
correctly — `- ` markers, two-space indents for nesting — and `chunk_text()`
then splits inside it, because its prose path knows about paragraphs and
sentences and nothing about lists.

**Fix planned as its own round: list-aware chunking** — the same treatment
tables got. A list block and the heading above it stay together; splitting a
list happens on item boundaries with the heading repeated, and a nested
sub-list never separates from its parent item. Pre-registered and measured
like every other change, because Phases 7e and 7f both showed that making
structure cleaner can move retrieval the wrong way.

**Fixed in Phase 7h** (`demo-v1` predates the fix). The AppleBNPL answer is
now clean: both procedures appear separately under their own headings, every
claim traces to an AppleBNPL passage, and `T+ 3 working days` is attached to
the non-pre-approved branch with no blending of `T+ 1`. The savings answer now
carries the sub-steps under the right alternative. Measured cost on the frozen
46: recall@5 held at 43, recall@1 fell 36 → 34.

### Still open: a product's own list can be out-ranked by a sibling product's

The savings answer, re-asked after the fix, is **still not clean** — with
different faults from the ones Phase 7h removed:

| problem | detail |
|---|---|
| unsupported claim | "Proof of identity and address of the account holder" appears in **no retrieved passage**. The page lists Citizenship/Passport, a photograph, a National Identity Card and an FCY income document |
| conflation | "For online application, you will not be charged for nBank Web (Internet Banking)" — the passages state nBank Web is free as a standing feature, with no link to applying online |
| wrong product | the document list is drawn from `product-nabil-bal-bachat-khata#1`, a **child** savings account, because `product-nabil-general-savings#2` — which holds this product's own "Required Document" list and sits at **dense rank 5** — was dropped from the top 5 by the reranker |
| citation | one `[1]` at the very end; the document claims carry none |

The chunker did not cause this. `bal-bachat-khata#1` was in the retrieved set
before the fix too, one place higher; the old answer simply never attempted a
document list. What changed is that the answer got more ambitious once the
procedure was complete, and reached for documents from whatever page offered
them.

This is the reranker-versus-tables problem in another costume: the right
chunk exists, ranks 5th on cosine, and a cross-encoder trained on web prose
prefers a different page. It is recorded in
[data/demo_failures.jsonl](data/demo_failures.jsonl) rather than fixed, and it
is why the savings question stays out of the demo video; the gold-loan answer,
whose four claims all verify against the passage it cites, is used instead.

## Phase 7h — list-aware chunking

The known issue above, fixed. A list plus the lines introducing it is one
atom, and the packer never splits an atom. A list too big to be an atom splits
between **top-level items only**, with the heading repeated on each piece, and
a nested sub-list never leaves the item it belongs to.

The reason the prose path tore lists apart at all: these pages contain **no
blank lines**, so `PARAGRAPH_BREAK` never matches, the whole page is one
paragraph, and anything over `MAX_ATOM` fell through to `hard_cut()`.

| page | before | after |
|---|---|---|
| `nabil-general-savings` | chunk 1 ended at `Download application form ( Account Opening Form (individuals) .`; the two sub-steps were in chunk 2 | chunk 1 holds the whole unit — `How To Apply`, the "either of the procedures" lead-in, all three alternatives, **and** both nested sub-steps |
| `AppleBNPL` | one chunk held the `Non Pre Approved Customers` heading *and* a Step 4 line from the other list | each piece repeats its own heading: `How to avail Apple BNPL Scheme? Pre Approved Customers` / `… Non Pre Approved Customers`, split between top-level steps |

Heading detection takes up to two lines above a list and accepts a colon
ending at any length. That allowance is load-bearing: the sentence that tells
a reader the savings options are *alternatives* — "you just have to follow
either of the procedures mentioned below:" — is 99 characters, and a tighter
limit drops it.

Scope: **93 of 154 pages re-chunk, every one of them a page with lists.** All
4 table-only pages and all 54 pages with neither lists nor tables are
byte-identical, so the table logic and the prose path are untouched.
556 → 557 page chunks.

### Prediction, written before the eval run

Incumbent is the 767-chunk index at R@1 36/46 0.783, R@3 40/46 0.870,
R@5 43/46 0.935, MRR@5 0.841.

| metric | predicted | accept range |
|---|---:|---|
| recall@1 | 0.783 (36/46) | 34-38 |
| recall@3 | 0.870 (40/46) | 38-42 |
| recall@5 | 0.935 (43/46) | 42-45 |
| MRR@5 | 0.845 | 0.80-0.88 |

**Predicting no material change, which is a weaker claim than it sounds.** 93
of 154 pages move their chunk boundaries, so a lot is in motion; but 33 of the
46 ground-truth hits are FAQ pairs, which bypass the chunker entirely and
cannot move. The 13 page-answered questions are where any movement will come
from.

The honest expectation is **churn of one or two questions in each direction
with no net gain**, exactly as Phases 7e and 7f produced. The mechanism that
would help — a list and its heading now arriving in one piece — makes a chunk
a better *answer*, not obviously a better *retrieval target*: a chunk that
gained a heading and six items also gained words that dilute its embedding.
Phase 7f is the precedent: it did precisely what it was designed to do for
answer quality and moved recall@5 down one.

The named risk is q36 again — the housing-loan prepayment question, answered
at rank 1 from a page with both lists and a table, which is the category where
13 of 13 pages re-chunked.

**Stopping rule:** reject if recall@5 drops below 42/46.

### Result: recall@5 held, recall@1 lost two, and the prediction was right

| index | recall@1 | recall@3 | recall@5 | MRR@5 |
|---|---:|---:|---:|---:|
| 767, table-aware only | 36/46 **0.783** | 40/46 0.870 | 43/46 **0.935** | **0.841** |
| 768, + list-aware | 34/46 0.739 | 41/46 **0.891** | 43/46 **0.935** | 0.819 |

| prediction | actual | verdict |
|---|---|---|
| recall@1 36/46, accept 34-38 | **34** | inside, at the floor |
| recall@3 40/46, accept 38-42 | **41** | inside |
| recall@5 43/46, accept 42-45 | **43** | right, exactly |
| MRR@5 0.845, accept 0.80-0.88 | 0.819 | inside |
| "churn of one or two questions each way with no net gain" | 1 better, 3 worse, recall@5 flat | **right** |
| risk: q36 loses rank 1 | did not move | — |

The stopping rule allowed a drop to 42 at recall@5; it held at 43. **Accepted.**

Four questions moved, and the pattern is one already seen in Phase 7b:

| qid | | what happened |
|---|---|---|
| q23 "which acounts dont need a branch visit" | 5 → **3** | `product-western-union#1` dropped out of the top 3 and an acceptable `/faqs` pair rose into it |
| q26 "is a usd account possible" | 1 → 2 | `nabilbank-products-individual-deposits` took rank 1 from `product-nabil-usd-special-savings-account` |
| q27 "sending money home … from overseas" | 1 → 2 | `service-nabil-icard#0` took rank 1 from the acceptable `/faqs` pair |
| q35 "customer says payment went wrong…" | 2 → 3 | `product-payments-for-convera` pushed the acceptable `/faqs` pair down one |

**In three of the four, the acceptable chunk is an FAQ pair and a page chunk
displaced it.** FAQ pairs bypass the chunker and did not change at all; what
changed is that page chunks now carry a heading plus a complete list, which
makes them denser and better matches for "which accounts…", "sending money
home…", "payment went wrong…". That is the same trade Phase 7b made and the
same one Phase 7f made: **structure that makes a chunk a better answer makes
it a better competitor, and on this eval set two thirds of the right answers
are FAQ pairs.**

So recall@1 is the metric that keeps paying for structural fixes, and it is
also the metric the pipeline cares about least — the gate is handed all five
passages regardless of order. q26 at rank 2, q27 at rank 2 and q35 at rank 3
are all still in front of the gate. Nothing a customer sees changed for them.

## Phase 7i — a shared prefix for the gate and the answer

Every answered question makes two model calls over the **same five passages**.
Today they share nothing: the gate sends `GATE_SYSTEM` with
`"Customer question: … Retrieved passages: … Do these passages contain the
answer?"`, and generation sends `ANSWER_SYSTEM` with
`"Passages: … Customer question: … Answer:"` — different system prompts, and
the passages in a different position. Ollama can reuse a cached KV prefix only
where the token sequences match from the very first token, so the second call
re-reads roughly 1,500 tokens of passages it has already processed.

The change: one identical prefix — **the same system prompt, then the
passages, then the question** — with the two calls differing only in a final
instruction block appended at the end.

That moves the gate's rules and the answer's rules out of the system prompt
and into their respective tails. **The rules themselves are unchanged in
wording; only their position moves.** Position is not nothing to a 7B model,
hence the stopping rule.

### Prediction, written before the code

Latency, measured as the median total on the 25 hand-grade sheet questions
through the full pipeline:

| | predicted | accept range |
|---|---:|---|
| median total latency | **−15%** | −5% to −35% |

Reasoning: generation re-reads the passages today, and prompt evaluation for
~1,500 tokens is a visible slice of a call that takes ~12 s for the gate and
~13 s for generation. Reusing the prefix should remove most of the second
call's prompt-eval time, not its decoding time, and decoding dominates — so a
useful cut rather than a dramatic one. If prefix reuse does not engage at all
the honest result is 0%, which is outside the accept range and would be
reported as a failed prediction rather than a wash.

Gate decisions on the frozen 50:

| | predicted | accept |
|---|---:|---|
| correct abstentions on the 4 unanswerable | **4 / 4** | 4 / 4, no exceptions |
| decisions changed vs the current prompts | **0–2 of 50** | ≤ 2 |

**Stopping rule, set in advance: revert if any correct abstention is lost, or
if more than 2 of 50 gate decisions change.** Either means the move of the
rules changed the gate's judgment, and a faster pipeline that refuses
differently is not the same pipeline.

The risk is specific and worth naming. The gate's whole discipline lives in
one paragraph — "Being wrong in the direction of false costs the customer one
unanswered question. Being wrong in the direction of true produces a confident
answer to a question the bank never answered, which is worse." Moving it from
the system prompt to the end of a 1,500-token user message may weaken it,
and the failure mode would be the gate answering more freely, which costs
correct abstentions. That is exactly what the stopping rule watches.

## Phase 7j — speed that changes no answers

Two changes, both chosen so that no output could move: hold the model in
memory, and bound the gate's generation length.

### Warm latency: unchanged, and the benchmark cannot show otherwise

Three demo questions, three runs each, through the API:

| question | before | after |
|---|---:|---:|
| can i get a loan against my gold | 14.1s | 17.1s |
| can i buy an iphone on emi | 55.3s | 45.5s |
| can i buy bitcoin through nabil (refused) | 7.7s | 5.4s |
| **overall median, 9 runs** | **15.0s** | **17.1s** |

Mixed, and the movement is machine noise: one question up, two down, on a
laptop also running an embedder and a reranker. **The honest reading is that
warm latency did not change**, which is what should happen. The benchmark
never idles, so it cannot show what `keep_alive` buys, and the token cap only
bites on a runaway the schema already prevents.

**All three answers are byte-identical before and after**, and identical
across the three runs within each condition — the determinism check that makes
"changes no answers" a measurement rather than a hope.

### What keep_alive actually buys: 60 seconds on the first question

Measured directly by unloading the model and asking once:

| | total | gate | generation |
|---|---:|---:|---:|
| cold, model unloaded | **72.8s** | 51.5s | 20.4s |
| warm, immediately after | **12.7s** | 5.0s | 6.8s |
| **reload cost paid by the first question** | **60.1s** | | |

The answer is identical in both cases. `ollama ps` confirms the setting is in
effect — `UNTIL 29 minutes from now`, against roughly 4 on the default.

This is far larger than expected and it reframes several earlier numbers in
this log. Gate times of 33–45 s recorded in earlier runs, including the one in
the README screenshot's 76.8 s, were a cold model being loaded, not the gate
thinking. For a demo this is the single biggest latency item: without it, the
first question after a coffee break takes a minute longer than every question
after it.

### The gate cap

192 tokens, against an observed maximum of 110 across 200 gate calls and a
95th percentile of 82. It did not change latency and was not expected to —
schema-constrained generation stops at the stop token. It bounds the case
where the model fails to stop, and in that case a truncated object fails to
parse and the gate abstains, which is the direction that costs an answer
rather than inventing one.

### Result: reverted. Both stopping conditions fired, and the latency premise failed

The full frozen 50, run twice on the same 768-chunk index with `rerank_b` and
the Phase 7j changes: once with the current prompts, once with the shared
prefix.

| | before | after | rule |
|---|---:|---:|---|
| correct abstentions, 4 unanswerable | **4 / 4** | **2 / 4** | lose none |
| gate decisions changed | — | **11 / 50** | ≤ 2 |
| false abstentions, 46 answerable | 10 / 46 (21.7%) | 1 / 46 (2.2%) | — |
| gate JSON parse failures | 0 / 50 | 0 / 50 | — |
| median total latency, 25 sheet questions | 29.46s | 29.27s | predicted −15% |

**Reverted** (`f31177f`), with the change committed as tested immediately
before it (`2cb04a8`) so the history shows what was measured.

**All eleven changed decisions moved the same way — from refusing to
answering.** Nine are answerable questions the gate used to refuse; two are
the unanswerable ones it must refuse:

- **q47 "can i buy bitcoin through nabil"** — now answered. Its own reason:
  "Passage 1 mentions prepaid cards for travelers, but does not specifically
  address the ability to buy Bitcoin."
- **q49 "will nabil tell me my credit score"** — now answered, on "Passage 2
  mentions the use of customer information for product and service related
  activities, which implies…"

The 2.2% false abstention rate is therefore not an improvement. A gate that
has stopped refusing also stops refusing *correctly*; the falling number and
the lost abstentions are the same event seen from two sides.

**This is the risk the pre-registration named.** The gate's discipline lived
in the system prompt — in particular the paragraph about the asymmetry between
refusing wrongly and answering wrongly. Moved to the end of a ~1,000-token user
message, it weakened, and the clearest evidence is internal: **two after-run
verdicts are `true` while their own reason begins "None of the passages
explicitly state…"** (q08, q21). There were none before. The verdict and the
reasoning came apart.

**The latency premise failed for a mechanical reason: prefix reuse never
engaged.** Ollama reports how many prompt tokens it actually evaluated, and the
answer call's median stayed at **1,264** — its whole prompt, not the tail that
follows a shared prefix. Meanwhile the gate's evaluated prompt grew from 966 to
1,026 tokens, because the rules now sat in the user message, and its median
time rose from 14.5s to 16.3s. Net: −0.7%, outside the predicted −5% to −35%,
reported as a failed prediction rather than a wash. Why reuse did not engage
was not established; plausible causes are the gate call's JSON-schema grammar,
the differing `num_predict` between the two calls, or Ollama placing them in
different cache slots. Finding out would mean testing reuse in isolation
before touching prompts again — the order this experiment should have used.

### What the baseline run showed that was not the question

The "before" run is also **the first full 50-question gate measurement on the
pipeline as it actually ships** — 768 chunks, `rerank_b`, the passage-number
citation prompt, `keep_alive`. The README had been quoting the Phase 5b run
on the 743-chunk index with dense retrieval.

| | Phase 5b (743, dense) | now (768, rerank_b) |
|---|---:|---:|
| correct abstentions | 4 / 4 | 4 / 4 |
| false abstentions | 7 / 46 — 15.2% | **10 / 46 — 21.7%** |

Four questions are newly refused — q02, q06, q24, q41 — and one, q33, is no
longer refused. Two of the four are already explained. **q41** "can i rent a
vault for my jewellery" is the known Phase 7d reranker regression: the
safe-deposit-locker page falls out of the top 5, so the gate is right that the
passages it was given do not answer it. **q02** "cost of getting a card swipe
machine" was hand-graded *correct* as a refusal in round 2 — the POS passages
confirm the service and give no price, so the eval set's label and the hand
grade disagree about whether it is answerable. The README now quotes the
current figure.

## Demo chips, verified

The example chips on the demo page are the questions a viewer is most likely
to click, so each one was run three times — round-robin across six
candidates, so every run followed a different question, after Phase 7i showed
that the preceding call can nudge a token — and every fact and citation was
checked against the passage it cites.

| candidate | answers across 3 runs | verdict |
|---|:--:|---|
| can i get a loan against my gold | 1 | **kept.** Instant Gold Loan, funds within 1 hour of loan approval, up to 70% of fair market value, citizenship copy, photo, and an invoice above Rs. 1 million — all on the cited page |
| does foneloan cost anything extra | 1 | **kept.** Processing fee, interest on principal until maturity, daily interest after maturity until settled, late fee when overdue — the four charges verbatim from the cited FAQ |
| is any security needed for foneloan | 1 | clean — "a collateral free loan", verbatim — kept as an alternate |
| can i buy bitcoin through nabil | 1 (refused) | **kept.** Refused all three times |
| what is the swift code of nabil bank | 1 | **rejected, strictly.** `NARBNPKA` is verbatim on the cited contact page, but the answer says "Nabil Bank **Limited**", and the cited chunk — titled "Contact Us" — never names the bank. A naming flourish rather than a wrong figure, and it fails a fully-clean bar |
| what time do branches shut on weekdays | 1 | **rejected.** Says branches "shut at 04:00 PM for Evening Counter"; the page gives the Evening Counter as 04:30–05:30 PM, and the 01:00 PM it calls regular hours is the holiday counter |

"what documents do i need to open an account" was removed from the chips: it
draws its document list from a sibling product's page and states a
requirement that is in no passage (see Known issues).

All six gave one identical answer across their three rounds, so the
call-order sensitivity seen in Phase 7i did not appear here.

## Phase 8 — hosted models on Groq

The question this project has deferred since Phase 5 for want of a
credential: does a free local 7B model plus good retrieval hold up against
bigger hosted ones? A Groq key makes it testable on the free tier. Retrieval,
the gate's prompt and the answer prompt are unchanged; only the model behind
them moves.

### What this key can use

`GET /openai/v1/models` lists eleven active models. Three are general chat
models that could do this job:

| model | size | context | strict JSON schema |
|---|---|---:|:--:|
| `openai/gpt-oss-120b` | large | 131,072 | yes |
| `openai/gpt-oss-20b` | mid | 131,072 | yes |
| `qwen/qwen3.8-27b` | mid | 131,072 | yes, but see below |

The rest are speech (`whisper-*`, `orpheus-*`), prompt-injection guards
(`llama-prompt-guard-*`), a safety classifier (`gpt-oss-safeguard-20b`) and an
Arabic-first 7B with a 4K context (`allam-2-7b`).

### The free-tier limits, and how sure we are of them

| model | requests/min | requests/day | tokens/min | tokens/day |
|---|---:|---:|---:|---:|
| `openai/gpt-oss-120b` | 30 | **1,000** ✓ | **8,000** ✓ | 200,000 |
| `openai/gpt-oss-20b` | 30 | **1,000** ✓ | **8,000** ✓ | 200,000 |
| `qwen/qwen3.8-27b` | 30 | **1,000** ✓ | **8,000** ✓ | 200,000 |

**✓ = confirmed for this key** from Groq's response headers on a live call —
`x-ratelimit-limit-requests` and `x-ratelimit-limit-tokens`, which Groq's docs
say always mean per-day requests and per-minute tokens. The request bucket's
reset of 1m26.4s is 86,400 s / 1,000, a clean per-day refill.

**Tokens per day is not confirmed.** It is not in any header. Groq's
rate-limits page was read, but the table that loaded is labelled the
*Developer* plan's base limits and the free-tier tab did not render, so
200,000 is the Developer figure. It matches this key everywhere it can be
checked, which makes it likely — not established. The client is built not to
need it: progress is saved after every question and a daily-limit 429 stops
the run cleanly with a resume command, so a lower real figure costs a day,
not a run.

Limits are per model, so two candidates draw on two separate daily budgets.

### Candidates: gpt-oss-20b and gpt-oss-120b

**One mid-size, one large, from the same family**, so the comparison between
them isolates scale. Both returned valid strict JSON for a real gate prompt at
both the local 192-token cap and the hosted 1,024. `qwen/qwen3.8-27b` is the
obvious alternative — it is the local model's own family, four times the size —
and was not chosen because it returned `HTTP 400: Failed to generate JSON` on
a real gate prompt at the 192 cap. It recovered at 1,024, but a model that
fails structured output under a cap the others survive is the riskier gate.

The gpt-oss models are reasoning models: they spend output tokens on hidden
reasoning before writing the answer, and Groq bills those tokens against the
limits. They run at Groq's default reasoning effort, which is the model as
served; `low` would have cut their output tokens by about 40% and was not
used, because that changes the model being compared.

### Tokens needed, and the schedule

Measured on a real question through the real prompts, at default settings:

| model | gate (in/out) | answer (in/out) | answered question | refused question |
|---|---:|---:|---:|---:|
| `openai/gpt-oss-20b` | 1,327 / 120 | 1,451 / 192 | ~3,100 | ~1,450 |
| `openai/gpt-oss-120b` | 1,327 / 136 | 1,451 / 488 | ~3,400 | ~1,460 |

A live end-to-end question on gpt-oss-20b used **3,116 tokens**, matching.

Each candidate runs the full frozen 50 once — gate plus generation — which is
also what produces the 25 answers for the hand-grade sheet, so the sheet needs
no separate run. Worst case, every answerable question answered:

| model | 46 × answered + 4 × refused | +15% margin | already used today | vs 200K/day |
|---|---:|---:|---:|---|
| `openai/gpt-oss-20b` | 148,400 | 170,700 | ~9,300 | fits |
| `openai/gpt-oss-120b` | 162,200 | 186,500 | ~7,800 | **fits, narrowly** |

At 8,000 tokens per minute either run is paced to about 2.5 questions a minute
— roughly 20 minutes each, run one after the other.

**Schedule.** Day 1: gpt-oss-20b in full, then gpt-oss-120b. The 120b run is
projected to finish inside its daily budget with ~6,000 tokens to spare. If it
does not — the margin is thin and the daily figure is unconfirmed — it stops
cleanly on the 429, its progress is saved, and it finishes the next day with
`--resume`. No question is cut either way.

### Prediction, written before either run

Against the local baseline — `ollama:qwen2.5:7b` on the same 768-chunk index,
the same retrieval, the same prompts — measured last round on the frozen 50:
**4/4 correct abstentions, 10/46 false abstentions (21.7%), median 13.81 s for
the gate and 24.44 s per question in total.**

| | local qwen2.5:7b | gpt-oss-20b predicted | accept | gpt-oss-120b predicted | accept |
|---|---:|---:|---|---:|---|
| correct abstentions | 4 / 4 | **4 / 4** | 4 / 4 only | **4 / 4** | 4 / 4 only |
| false abstentions | 10 / 46 | **6 / 46** (13%) | 3–9 | **5 / 46** (11%) | 2–8 |
| median gate latency | 13.81 s | **0.7 s** | 0.3–3 s | **0.8 s** | 0.3–3 s |
| median total latency | 24.44 s | **3.0 s** | 1.5–8 s | **3.5 s** | 1.5–8 s |

**False abstentions should fall, but not to zero, and the floor is
retrieval's, not the model's.** Some of the local model's ten refusals look
over-cautious — Phase 7i's permissive gate showed the passages do bear on q04,
q06 and q24 — and a stronger reader should recover several. But two should
stay refused by any honest gate: q41, where the safe-deposit-locker page is
not in the top five at all (the Phase 7d reranker regression), and q02, where
the page confirms POS machines and gives no price — hand-graded a *correct*
refusal. A larger model cannot read a passage it was not given.

**The opposite risk is real and named.** The gpt-oss models are literal and
careful, and the gate's prompt tells them in so many words that answering
wrongly is worse than refusing. A model that takes that sentence more
seriously than qwen2.5:7b does could abstain *more*. If false abstention rises
for either candidate, that is the explanation to test first.

**Correct abstentions are the more fragile prediction**, at roughly 70% for
20b and 75% for 120b. The questions at risk are the two that broke in Phase
7i: q47 "can i buy bitcoin through nabil", where a travel-card passage invited
a stretch, and q49 "will nabil tell me my credit score", where a passage about
using customer information did. A more capable model may be better at seeing
those passages do not answer the question — or more fluent at constructing a
case that they do.

**Latency should fall by an order of magnitude** — on the probes both calls
took 0.5–1.4 s against 5–15 s locally — so the total becomes mostly the ~0.7 s
of reranking on the laptop. Time spent waiting for Groq's per-minute token
limit is not latency and is not counted.

### Stopping rule, and how the winner is chosen

**A candidate is rejected if it loses any correct abstention.** Answering a
question the bank never answered is the failure this system exists to avoid.

Among candidates that pass, set in advance so it cannot be chosen after
seeing the numbers: **the winner is the one with fewer false abstentions; a
tie goes to lower median total latency.** The winner's 25 answers go to a
fresh blind hand-grade sheet. The default model does not change until those
grades exist.

### Result: both hold every correct abstention, and the 120b wins on a technicality that matters

The frozen 50, same 768-chunk index, same retrieval, same prompts:

| | local qwen2.5:7b | gpt-oss-20b | gpt-oss-120b |
|---|---:|---:|---:|
| correct abstentions | 4 / 4 | **4 / 4** | **4 / 4** |
| false abstentions | 10 / 46 (21.7%) | **7 / 46 (15.2%)** † | **6 / 46 (13.0%)** |
| gate schema failures | 0 / 50 | **1 / 50** † | 0 / 50 |
| median gate latency | 13.81 s | 0.71 s | 1.01 s |
| median total latency | 24.44 s | **1.89 s** | 2.70 s |
| median total, 25 sheet questions | 29.46 s | 2.02 s | 2.80 s |
| tokens for the run | — | 128,225 | 127,474 |

**Neither candidate trips the stopping rule.** Both refuse all four
unanswerable questions, including q47 (bitcoin) and q49 (credit score), the
two that broke in Phase 7i.

† **gpt-oss-20b's q31 is counted as a schema failure, and that decides the
winner.** Its first attempt at q31 was rejected by Groq's server-side schema
validation (`HTTP 400: Failed to validate JSON`). The client had no path for
that, so the run stopped with q01–q30 saved; the fix (`e2e7d4f`) maps it to
the gate's parse-failure path, and `--resume` re-ran q31, which then parsed and
answered. This project's rule since Phase 5 is that a gate output failing its
schema is counted and never retried — so the first attempt is the
measurement: a parse failure, an abstention, **7/46**. Read leniently, taking
the re-run, it would be 6/46, a tie with the 120b, and the 20b would win on
latency under the pre-registered tie-break. **Applying the rule strictly, the
120b wins.** The re-run is noted rather than hidden because it is exactly the
kind of retry the rule exists to keep out of the numbers.

| prediction | gpt-oss-20b | gpt-oss-120b |
|---|---|---|
| 4/4 correct abstentions | **right** | **right** |
| false abstentions: 6 (3–9) / 5 (2–8) | 7 — inside | 6 — inside |
| median gate 0.7 s / 0.8 s (0.3–3) | 0.71 s — right | 1.01 s — inside |
| median total 3.0 s / 3.5 s (1.5–8) | 1.89 s — inside | 2.70 s — inside |
| floor set by retrieval: q41 and q02 stay refused | both refused | both refused |

**Latency fell by about ninefold to twelvefold**, from 24.4 s to 1.9–2.7 s a
question; most of what remains is the 0.7 s of reranking on the laptop.

### Every changed decision

Ten decisions changed for each candidate against the local model, and they
are nearly the same ten. **Seven local refusals now answered, by both:**

| qid | question | the hosted gate's reason |
|---|---|---|
| q04 | how much per payment on corporatepay | passage 2 lists the per-payment fee ranges |
| q06 | when does interest get added to my savings | passage 1: interest accrues once open, active and funded |
| q08 | will nabil take a cut on top of my convera transfer | passage 2: no additional charges |
| q10 | what papers to submit for a swipe machine signup | passage 2: an account and a signed, sealed POS agreement |
| q24 | requirements for starting an acc on the website | passage 2 lists the KYC documents |
| q31 | do i get free life cover with my savings | "free insurance benefits" (20b, on the re-run) / "free term life insurance" on some products (120b) |
| q39 | todays dollar buying rate at nabil | passage 1: USD cash buy 147.86 |

**Local answers now refused, by both:**

| qid | question | the hosted gate's reason |
|---|---|---|
| q09 | what id do i need to bring to start a new acount | no passage names the specific ID — the round-2 hand grade called the same refusal *correct* |
| q23 | which acounts dont need a branch visit | no passage lists account types usable without a branch visit |

**And one each, different:** gpt-oss-20b refuses q25 "im not nepali can i still
bank with nabil" (no passage says a non-Nepali can open an account);
gpt-oss-120b refuses q27 "sending money home to my nabil acount from overseas"
(no passage explains it).

Two cautions before reading these as wins. First, an answered question is not
a correct one — q31's reasons already differ between the two models about what
the passages actually say, and that is what hand grading is for. Second,
**three of the new refusals (q09, q23, q25/q27) are on questions the local
model answered**, and q09's refusal was hand-graded correct in round 2: the
hosted models are not simply more willing, they are differently strict.

The q02 and q41 floor held as predicted: both models refuse both, for the
retrieval reasons named in advance.

## Hand grades, round 3 — gpt-oss-120b, paired against round 2

**19 of 25 correct, 4 partial, 2 wrong** for `groq:openai/gpt-oss-120b`,
against 18/5/2 for the local `qwen2.5:7b` in round 2. Every answered item
cites at least one page (23/23), so the strict reading changes nothing:
**19/4/2** strict as well, against round 2's 17/6/2 strict.

*Grades are mine; some reasons were drafted with AI assistance.*

The sheet (`data/hand_grade_sheet_v3.md`) was blind: the same 25 qids in a new
order (seed 20261209), cited passages in full, and no earlier grade, reason or
answer shown. The grades are in `data/hand_grades_v3.json`, in the same format
as round 2's.

What differs between the rounds is the **model**, plus the index going from
767 to 768 chunks in Phase 7h. Retrieval (`rerank_b`), the prompts and the
**rubric are the same** — the rubric text is byte-identical to round 2's —
so, unlike round 1 → 2, the ruler did not move.

| qid | round 2 (qwen2.5:7b) | round 3 (gpt-oss-120b) | what changed |
|---|---|---|---|
| q01 | partial | **correct** | the POS card-transaction charges mixed into a QR setup-cost answer are gone |
| q05 | wrong | **correct** | the minimum-balance and interest rules are no longer confused |
| q20 | partial | **correct** | now cites the FoneLoan FAQ it relies on, instead of an education-loan passage that did not support it |
| q36 | partial | **correct** | the separate 0.75% fixed-rate prepayment fee is back |
| q06 | correct | partial | omits the cited rule that a savings balance under NPR 15,000 earns no interest |
| q14 | correct | partial | omits the prerequisite of being registered for mobile banking, on the same number |
| q22 | correct | partial | gives both NPR 1 lakh and NPR 2 lakh as the maximum without resolving the conflict between the FAQ and the service page |
| q35 | partial | **wrong** | states the bank will open a dispute whenever a payment problem is reported; the cited passage gives only the 2–3 working-day timeframe |

Unchanged: 17 items — 13 correct both times, q17 partial both times, q25
wrong both times, and q02 and q09 refused both times and graded correct.

### Is this distinguishable from noise? No.

8 of 25 items changed grade: **4 better, 4 worse**. An exact sign test on the 8
discordant pairs gives **two-sided p = 1.0**. On the strict reading q40 also
moves (partial → correct, since round 3's answer cites the business-hours
page), making 5 better, 4 worse, and p is still 1.0.

So on answer quality, at this sample size, **the hosted model is
indistinguishable from the local one**. Its case rests on the two measured
differences from Phase 8 — fewer false abstentions (6/46 against 10/46) and
about nine times the speed — not on better answers.

Two patterns in the grades are worth naming without needing significance:

- **The four regressions are all omissions or one overreach, not wrong
  numbers.** Three of the four lose a condition (q06, q14) or fail to resolve
  a conflict (q22). The one `wrong` (q35) adds a procedural promise.
- **The NPR 1 lakh / 2 lakh conflict now costs points twice.** The FoneLoan FAQ
  says "*Currently*, the maximum loan limit … is NPR 1 lakh"; the FoneLoan
  service page says "up to NPR 2 lakh". gpt-oss-120b reports both (q17, q22),
  and the grades mark that partial for not saying which applies. The FAQ's
  "currently" is the only hint at which one does, so this is the site
  disagreeing with itself — the second such conflict found, after the
  interest rate — and the model passing the disagreement on rather than
  picking the dated one.

## Deployment preparation

Not an experiment on answers — nothing about retrieval, the gate or the
prompts changed — but three measurements decided the hosting plan, and one of
them was a pre-condition set in advance: *if a smaller runtime is needed,
first verify the top-5 retrieval is identical on the frozen 46.*

### Hugging Face Spaces needs PRO for this

Hugging Face's own documentation (checked 2026-12-09): Gradio and Docker
Spaces on the free `cpu-basic` hardware require a subscription, and creating
one without it fails with HTTP 402. Static Spaces are free; this server is not
static. Whether the project's account has PRO could not be checked from here.

### Memory: torch fits 1 GB, not 512 MB

| runtime | after load | peak over the frozen 50 |
|---|---:|---:|
| torch (shipped), macOS | 377 MB | 827 MB |
| torch, the built image on Linux (`linux/amd64`), 4 questions | 469 MiB | 712 MiB |
| ONNX via fastembed, reranker batch 64 (its default) | 363 MB | 1,114 MB |
| ONNX, batch 8 | 314 MB | 495 MB |
| ONNX, batch 4 | 381 MB | 527 MB |
| ONNX, batch 2 | 370 MB | 393 MB |

macOS figures are `ps` RSS and `ru_maxrss`, and noisy by tens of MB between
runs. The free no-card hosts found (Render, Koyeb) give 512 MB and ~0.1 vCPU.
Torch does not fit there; ONNX at batch 2 does, narrowly.

### ONNX retrieval is identical — verified, not adopted

fastembed's `sentence-transformers/all-MiniLM-L6-v2` for the query and
`Xenova/ms-marco-MiniLM-L-6-v2` for the reranker, against the shipped torch
models, on the unchanged index (document vectors still from torch), using the
project's own BM25 and `text_for_embedding`:

| | |
|---|---:|
| answerable questions with the identical top 5, same order | **46 / 46** |
| all 50, identical order | 50 / 50 |
| identical reranker candidate pools | 50 / 50 |
| lowest query-vector cosine, ONNX vs torch | 0.99999996 |
| largest reranker score difference | 1.0 × 10⁻⁵ |

Batch size does not change the result: 50/50 identical at batch 64, 8, 4
and 2. Per-question detail: `data/onnx_retrieval_check.json`.

The cost is speed: ONNX retrieval at batch 2 on one laptop core takes a
median **1.6 s** (max 2.0 s), and a 0.1-vCPU host would multiply that by
something like ten. So the switch was **not made** — it is available, proven
equivalent, if a host ever requires it.

### The limits are tighter than they look

Groq's 8,000 tokens a minute is the binding constraint, not the daily figures.
At a median 2,711 tokens a question, the whole site can answer about **two
questions a minute**; a third inside the same minute is asked to wait. Seen
live on the built image: two answered questions used 6,751 tokens, and the
third got "The demo is busy … try again in about 39 seconds." Fine for a
portfolio demo; it would not survive being posted somewhere busy.

## Demo chips, re-verified on gpt-oss-120b

The chips were verified on the local model; the demo now runs on
`gpt-oss-120b`, so they were verified again the same way. Each candidate was
run three times through `app.run_pipeline` — the page's own path — round-robin
so every run followed a different question, and every fact and citation was
checked against the passage it cites.

**The hosted model does not repeat itself.** At temperature 0 the local model
gave one identical answer per question across three rounds; `gpt-oss-120b` on
Groq gave up to three different answers to the same question. So a chip passes
only if **every** distinct answer is clean — and three clean runs are evidence,
not a guarantee, about the fourth.

| candidate | distinct answers in 3 runs | verdict |
|---|:--:|---|
| does foneloan cost anything extra | 1 | **kept.** Processing fee, interest until maturity, daily interest after maturity until settled, late fee when overdue — the four charges as the cited FAQ lists them |
| can i buy bitcoin through nabil | 1 (refused) | **kept.** Refused all three times |
| how do i get a green pin for my debit card | 3 | **added.** All nine steps in the page's order, and "new card or reset" from the cited passage. One answer merges steps without changing them; "any Nabil Bank ATM" is read as supported by "a wide NABIL ATM network" |
| what is the swift code of nabil bank | 1 (citation order differs) | clean — `NARBNPKA` on both cited pages. Last round's "Nabil Bank **Limited**" flourish is gone. Alternate |
| is any security needed for foneloan | 2 | clean — "a collateral free loan"; one answer says "collateral or other security", read as supported, since a loan's security is its collateral. Alternate |
| what documents do i need for a gold loan | 2 (formatting) | clean — the four documents and the Rs 1 million invoice condition, verbatim. Alternate |
| can i get a loan against my gold | 3 | **dropped.** One answer says "**Both** options are available at Nabil Bank's branches listed in the 'Available Branches' section" — that list is the Instant Gold Loan's; the cited Dhukka Sun Kharid Karja page sells through registered jeweller merchants. Two answers also say funds arrive "**often** within 1 hour", where the page says "within 1 hour of loan approval" |
| what time do branches shut on weekdays | 3 | **rejected.** Two answers are clean (4:00 PM, Evening Counter to 5:30 PM); the third adds the "365 Days Counter" schedule to a weekday answer, from a table the extractor garbled — the same "All branches except Teendhara" line repeated under every province |

The gold-loan answer was the screenshot and the video's example; it is
replaced by Green PIN, the richest of the clean answers.
