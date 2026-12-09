# Nabil Bank RAG

A retrieval-augmented question answering system over Nabil Bank's public
website, built to be **measured** rather than demonstrated: every change was
predicted in writing first, tested against a frozen evaluation set, and kept
or rejected on the result.

It is allowed to say "I don't know". The demo runs on `gpt-oss-120b`, hosted
on Groq's free tier; the same pipeline still runs entirely on a laptop — a
local 7B model, no API key, no vector database — with one environment
variable (`NABIL_MODEL=ollama:qwen2.5:7b`). It is
[deployment-ready but not deployed](#deployment-ready-not-deployed): there is
no public instance.

![The demo answering "how do i get a green pin for my debit card" — nine
steps, each with a numbered citation chip, the time split into finding,
checking and writing, and the five pages retrieval found shown as cards
beneath it.](docs/demo.png)

*Each numbered chip is a citation the server resolved to that passage's own
URL; hovering one highlights its source card. The cards appear under a second
in, while the model is still deciding whether they answer the question at all.
Captured on the current 768-chunk index with `gpt-oss-120b`: 3.0 s. The
[empty page](docs/demo-empty.png) and a [refusal](docs/demo-refusal.png) (1.4 s)
are captured too.*

---

## How it works

```
nabilbank.com          crawl          154 pages, raw HTML kept on disk
      ↓                chunk          768 chunks: 557 from pages, 211 FAQ pairs
      ↓                embed          all-MiniLM-L6-v2, 384-dim, L2-normalised
      ↓                retrieve       dense cosine ∪ BM25, top 20 each
      ↓                rerank         cross-encoder/ms-marco-MiniLM-L-6-v2 → top 5
      ↓                gate           a model decides: do these 5 answer it?
      ↓                               no → "Nabil's website doesn't cover this."
      ↓                generate       yes → answer, each fact cited [2]
   answer + sources    map            [2] → that passage's URL, in code
```

Retrieval is a brute-force dot product over a 768×384 numpy array. There is no
vector database because at this size there is no reason for one: the search
takes **~9 ms**, and the two model calls take **~25 s** on the local model or
**~2 s** on the hosted one.

The gate exists because a similarity threshold cannot do its job. Measured on
the frozen set, the best-match score for *unanswerable* questions (median
0.5213) sat **above** the median for answerable ones (0.5123) — the
distributions overlap completely, so no cutoff separates them. A model reading
the passages does better.

## Results

All figures below are measurements, each with its sample size. The eval set was
frozen before any of them were taken.

**Retrieval** — 46 answerable questions, 768-chunk index:

| | recall@1 | recall@3 | recall@5 | MRR@5 |
|---|---:|---:|---:|---:|
| dense only (767-chunk index) | 33/46 0.717 | 42/46 0.913 | 44/46 0.957 | 0.825 |
| **dense + BM25 + reranker** | **34/46 0.739** | **41/46 0.891** | **43/46 0.935** | **0.819** |

**Abstention** — all 50 questions, 768-chunk index, reranked retrieval:

| | hosted `gpt-oss-120b` (the demo) | local `qwen2.5:7b` |
|---|---:|---:|
| unanswerable questions correctly refused | **4 / 4** | **4 / 4** |
| answerable questions wrongly refused | **6 / 46 — 13.0%** | 10 / 46 — 21.7% |
| gate JSON failing its schema | **0 / 50** | **0 / 50** |
| median time per question | **2.7 s** | 24.4 s |

The hosted model was chosen on these numbers, against a stopping rule written
before the run: it would have been rejected for losing any correct refusal.
[Phase 8](docs/EXPERIMENTS.md#phase-8--hosted-models-on-groq) has every
decision that changed.

The local refusal rate was 15.2% on an earlier configuration. Of the four questions
newly refused, one is a known reranker regression and one was hand-graded a
*correct* refusal — the page confirms the product and gives no price. Details
in [the experiments log](docs/EXPERIMENTS.md).

**Answer correctness** — 25 questions hand-graded by the author, the same
25 and the same rubric for both models:

| | correct | partial | wrong |
|---|---:|---:|---:|
| local `qwen2.5:7b`, as graded (767-chunk index) | 18 | 5 | 2 |
| local `qwen2.5:7b`, strict: an answer citing no page is capped at partial | 17 | 6 | 2 |
| hosted `gpt-oss-120b`, as graded (768-chunk index) | 19 | 4 | 2 |
| hosted `gpt-oss-120b`, strict | 19 | 4 | 2 |

*Grades are mine; some reasons were drafted with AI assistance.*

The two models are **indistinguishable on correctness** at this sample size:
paired on the same 25 questions, 4 grades improved and 4 got worse (exact sign
test, p = 1.0). [Round 3 details](docs/EXPERIMENTS.md#hand-grades-round-3--gpt-oss-120b-paired-against-round-2).

**Citations and numbers** — 23 answered questions:

| | |
|---|---|
| answers citing nothing | **0 / 23** (was 1 / 23 before the format change) |
| citation numbers pointing outside the retrieved set | **0 / 23** |
| figures traceable to a passage the answer was given | **34 / 34** |
| answers citing a page that does not contain the claim | **3 / 23** |

**Latency, hosted (the demo's default):** a median of **2.7 s** a question
over the frozen 50 on `gpt-oss-120b`, of which ~0.7 s is reranking on the
server's own CPU. Groq's free tier costs nothing per token; its limits are
what the container's rate limits are sized against.

**Latency, local**, per question with the model already loaded: retrieval ~9 ms ·
reranking ~719 ms · gate ~5–8 s · generation ~7–40 s depending on answer
length. A median of **15 s** over the three demo questions, **5 s** for a
refusal. The model is held in memory for 30 minutes, because the first
question after an unload costs **60 s more** than the next one. Cost: nothing
per token, on a 7B model that fills a 4.6 GB GPU.

## Key decisions, and what they cost

**The eval set was frozen before anything was measured.** 50 questions written
from the FAQ corpus and the live site, 46 answerable with a list of acceptable
URLs, 4 deliberately unanswerable. One label was later corrected — q46 was
marked out-of-scope and the fact is on two indexed pages — and the correction
is a separate commit from the re-run, so the history shows both numbers. Two
other labels look too narrow and were **left alone**: widening a label after
seeing what a run retrieved is how an eval set stops being a test.

**An LLM judge was built, measured against hand grades, and rejected.** Its
grades were committed before any hand grade existed, so the ordering rules out
contamination. Agreement was **κ = 0.167** on 25 items; a redesign splitting
the judgment into faithfulness and completeness reached **κ = 0.436**, still
too low to use, with a bootstrap interval spanning "useless" to "good". The
failure had a shape: it never used "partially correct", because it checked
whether claims were supported and never whether the answer was complete. All
correctness numbers in this README are therefore hand grades, with the sample
size stated.

**Hybrid retrieval was rejected by its own stopping rule.** BM25 fused with
dense by reciprocal rank fusion lost three questions at recall@5 (44 → 41 of
46) against a rule that allowed one, and it did not fix the lexical query it
was built for. Rank fusion discards the scores and keeps only the order, so it
cannot tell a rare-token match from a common-word one.

**The cross-encoder was adopted despite a known weakness.** It reaches answers
dense retrieval cannot: one chunk sits at dense rank 200 of 768, another at
rank 674, and the lexical arm nominates them for the reranker to confirm. The
cost is that **`ms-marco-MiniLM-L-6-v2` prefers prose to tables.** For "what
rate do savings accounts pay", the interest-rate table scores **−2.503**
against **+1.113** for a page of prose about deposits, landing 6th — one place
outside the cut — while plain dense retrieval puts it at rank 2. Two phases of
making that table cleaner moved it no closer. It was adopted on an asymmetry:
dense rank 674 is unreachable, whereas dense rank 2 is recoverable by a better
reranker later.

## Known limitations

- **The eval set is too small to separate the remaining options.** Every
  change in the last four phases moved recall@5 by exactly ±1 question. One
  question is 2.2 points. Retrieval is frozen for that reason; further tuning
  would be fitting a stack to 46 strings.
- **The reranker demotes tables**, which is why the one question about
  interest rates is answered from product cards rather than the rate table.
- **A product's own list can be out-ranked by a sibling product's.** The
  savings-account answer draws its document list from a child-account page,
  because the chunk holding the right list ranks 5th and the reranker drops
  it. It also states one document that is in no retrieved passage.
- **3 of 23 answers cite a page that does not contain the claim.** The right
  passage was retrieved and a different one credited. Citation *presence* is
  fixed; citation *precision* is not.
- **Correctness rests on 25 hand grades by one person**, on a sample
  deliberately weighted toward fee questions. The round-to-round difference
  (9 better, 5 worse) is **not** distinguishable from noise (p = 0.424), and
  the rubric changed between rounds.
- **The corpus is incomplete and the site moves.** 154 of ~700 sitemap URLs
  were kept by design; the bank edited three pages mid-project, and two of its
  own pages disagree about an interest rate.
- 11 of 768 chunks exceed the embedder's 256-token window and are silently
  truncated at embed time.

## Future work

- **A stronger embedder and reranker.** `all-MiniLM-L6-v2` (384-dim, 22M) and
  `ms-marco-MiniLM-L-6-v2` are the smallest useful models of their kind. The
  table weakness above is a property of the reranker's training data, not of
  this corpus.
- **A bigger evaluation set**, several times 46, with more table-answered and
  more lexically-keyed questions. That is the only thing that would settle
  dense versus reranked, and it is worth more than any further tuning.
- **A frontier-model comparison.** The hosted round used Groq's free tier
  (Phase 8: `gpt-oss-120b` kept 4/4 correct refusals and cut false refusals
  from 10/46 to 6/46). The same comparison against an Anthropic model
  (`NABIL_MODEL=anthropic:claude-haiku-5-5`) is written and waiting on a
  credential.
- Fixing the sibling-product retrieval above, and measuring citation precision
  rather than only presence.

## Running it

```bash
python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt

# the corpus is NOT in the repository — rebuild it (~13 minutes, 4s per page,
# polite by design; raw HTML is saved so the extractor can change without
# re-crawling)
python crawl.py sitemap.xml
python faq_extract.py
python chunk.py
python embed.py

# the default model is gpt-oss-120b on Groq: put GROQ_API_KEY=... in a .env
# file at the repository root (it is gitignored). Or run everything locally:
#   export NABIL_MODEL=ollama:qwen2.5:7b      (needs Ollama: brew services start ollama)

# ask one question from the terminal
python answer.py "how do i open a savings account"

# measure retrieval against the frozen eval set
python evaluate.py

# the web demo; GET /health names the model it is running
uvicorn app:app --reload        # http://127.0.0.1:8000
```

`data/` is gitignored apart from the evaluation set, the hand grades and the
result files, because the corpus is the bank's content and should be fetched
from the bank. `crawl.py --reextract` rebuilds `data/pages.jsonl` from saved
HTML with no network access.

Tests: `pytest tests/test_units.py` needs nothing but the index and never
calls a hosted API; `pytest` also runs the end-to-end tests, which run on the
local model and skip themselves unless Ollama is running.

## Deployment-ready, not deployed

There is no public instance, and no URL for one. What a deployment needs is in
the repository, built and tested locally:

- **Container** — the `Dockerfile` builds the server with CPU-only torch, both
  retrieval models baked in, and every package pinned to `requirements.txt`.
  Built and run as `linux/amd64`: a 611 MB image, 712 MiB peak memory.
- **Rate limits** — `limits.py`, sized against Groq's free tier: per visitor
  (4 questions a minute, 20 a day) and site-wide (tokens per minute, tokens
  per day, questions per day). A limit answers with HTTP 429, a
  `Retry-After`, and a sentence the page shows. The binding one is Groq's
  8,000 tokens a minute: about two questions a minute for the whole site.
- **Secrets** — the Groq key is read from the environment and nowhere else:
  the gitignored `.env` locally, a host's secret store when deployed.
  `.dockerignore` and `.gcloudignore` both exclude `.env`, tests check that
  they do, and the built image was checked to contain no key.
- **Privacy** — no IP addresses or questions are stored. Visitors are counted
  under a keyed hash that exists only in memory, and the access log is off.
  Questions are capped at 300 characters.
- **[docs/DEPLOY.md](docs/DEPLOY.md)** — step-by-step instructions for Google
  Cloud Run and Hugging Face Spaces (whose Docker Spaces need a PRO plan),
  and the checks to run after deploying.

## Documentation

- **[docs/EXPERIMENTS.md](docs/EXPERIMENTS.md)** — the full phase-by-phase log:
  every prediction written before its run, every result, and the ones that
  contradicted the prediction.
- [data/demo_failures.jsonl](data/demo_failures.jsonl) — answers the demo
  got wrong, with diagnoses. Kept separate from the eval set: questions written
  after seeing a system's output cannot measure that system.
- [docs/SECRETS-SCAN.md](docs/SECRETS-SCAN.md) — the pre-publication scan of
  the full git history.
- [docs/DEPLOY.md](docs/DEPLOY.md) — the container, its rate limits and
  privacy rules, and step-by-step hosting instructions.

---

*An independent learning project. Not affiliated with, endorsed by, or
connected to Nabil Bank. All bank content is the bank's own, fetched from its
public website; answers are generated by a language model and may be wrong.*
