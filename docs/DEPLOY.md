# Deploying the demo

The server is one container (`Dockerfile`) that runs on any container host.
This page covers the two hosts worth using and the steps that must be done by
hand in a browser — account, billing, secret. Nothing here needs the Groq key
to be typed into a terminal, a file in this repository, or a chat.

## What the container does

- Serves the page and `/ask/stream` on `$PORT` (7860 if unset).
- Answers with `groq:openai/gpt-oss-120b`. The key is read from the
  `GROQ_API_KEY` environment variable, which the host fills from its secret
  store. It is not in the image, and `.dockerignore` / `.gcloudignore` keep
  `.env` out of every upload (a unit test checks both).
- Limits, all in memory (`limits.py`), sized against Groq's free tier:

  | limit | default | why |
  |---|---:|---|
  | per visitor, per minute | 4 | fairness |
  | per visitor, per day | 20 | one visitor cannot spend the whole day |
  | site, tokens per minute | 7,500 | Groq allows 8,000; ~2 questions a minute |
  | site, tokens per day | 140,000 | 70% of Groq's published 200,000 (not confirmed for the free tier) — about 50 answered questions |
  | site, questions per day | 300 | ≤ 600 of Groq's 1,000 requests a day |
  | question length | 300 characters | the frozen set's longest is 63 |

  Each limit answers with HTTP 429, a `Retry-After` header and a sentence the
  page shows as it is. If Groq refuses anyway, the server stops admitting
  questions for as long as Groq says, and the page says the demo has reached
  its allowance; Groq's own error text (which can include the account's
  organisation id) is never shown.
- **No IP addresses or questions are stored.** A visitor is counted under an
  HMAC of their address with a random key that exists only in memory; uvicorn
  runs with `--no-access-log`. *The host's own logs are a separate matter* —
  see the Cloud Run step that turns off its request log.
- **Run exactly one instance.** The limits live in the process; two instances
  would each allow the full amount.

Memory, measured on the built image under Linux: peak 712 MiB (see
"Measured" at the end).

## Before either host: the index files

The image needs `data/embeddings.npy` and `data/chunk_meta.jsonl` (1.7 MB),
built by `python embed.py`. They are gitignored, because the chunk text is the
bank's content, so they come from your machine's working copy:

- **Cloud Run** uploads them to *your private* build bucket; they end up in a
  private image. Nothing becomes public except the running page.
- **A Hugging Face Space** is a git repository, and a public Space's files can
  be browsed and downloaded by anyone. Uploading the index there publishes
  the chunk text. Decide whether that is acceptable before choosing that path.

---

## Path A — Hugging Face Spaces (needs a PRO subscription)

Hugging Face's documentation, checked 2026-12-09: *"Gradio and Docker Spaces
run on compute: on the free `cpu-basic` hardware, they require a subscription
(PRO for users, Team or Enterprise for organizations)"*, and without one,
creating such a Space *"fails with a payment error (HTTP 402)"*. Only static
Spaces are free, and this server is not static. CPU Basic itself is 2 vCPU /
16 GB and sleeps after 48 hours without visitors.

If your account has PRO:

1. **huggingface.co → New → Space.** Name it, licence your choice, SDK
   **Docker**, template **Blank**, hardware **CPU basic**, visibility
   **Public**. Create.
2. In the Space: **Settings → Variables and secrets → New secret.** Name
   `GROQ_API_KEY`, value: your key (paste it there, and only there). Save.
3. On your machine, log in once (`hf auth login` — it asks for an access
   token from huggingface.co → Settings → Access Tokens, with *write*
   permission; paste it at that prompt, nowhere else).
4. Upload, from the repository root (replace `USER/SPACE`):

   ```bash
   hf upload USER/SPACE docs/space_README.md README.md --repo-type space
   hf upload USER/SPACE . . --repo-type space \
     --include "Dockerfile" "requirements*.txt" "*.py" "static/*" \
               "data/embeddings.npy" "data/chunk_meta.jsonl" \
     --exclude ".env" "tests/*" "venv/*"
   ```

   The Space builds the image itself (5–10 minutes the first time). The
   URL is `https://USER-SPACE.hf.space`.
5. Do the checks under "After deploying".

## Path B — Google Cloud Run (free tier; a card is required)

Cloud Run's free tier is a monthly allowance — 2 million requests and, with
request-based billing, 180,000 vCPU-seconds and 360,000 GiB-seconds (Google's
pricing page, checked 2026-12-09; based on us-central1 prices). At this
demo's limits — at most ~50 answered questions a day, each holding an
instance for a few seconds — it uses a small fraction of that. Google requires
a billing account with a card to use Cloud Run at all; usage inside the free
tier is not charged. The steps below add a budget alert so a surprise cannot
go unnoticed.

It runs the image exactly as built and tested, torch included, with 2 GiB.

1. **console.cloud.google.com** → sign in → accept the terms → create a
   **project** (any name). When asked, create a **billing account** and add a
   card.
2. **Billing → Budgets & alerts → Create budget**: this project, amount
   **$1**, alerts at 50% / 100%. (An alert, not a cap — it emails you.)
3. **APIs & Services → Enable APIs**: enable **Cloud Run Admin API**,
   **Cloud Build API**, **Artifact Registry API**, **Secret Manager API**.
4. **Security → Secret Manager → Create secret**: name `groq-api-key`,
   secret value: your key (paste it there, and only there). Create.
5. Install the gcloud CLI (`brew install --cask google-cloud-sdk`), then in a
   terminal: `gcloud auth login` (opens the browser) and
   `gcloud config set project PROJECT_ID`.
6. Grant the runtime access to the secret: **Secret Manager → groq-api-key →
   Permissions → Grant access**: principal
   `PROJECT_NUMBER-compute@developer.gserviceaccount.com` (the project number
   is on the console's home page), role **Secret Manager Secret Accessor**.
7. Deploy, from the repository root:

   ```bash
   gcloud run deploy nabil-rag --source . --region us-central1 \
     --allow-unauthenticated \
     --memory 2Gi --cpu 1 --cpu-boost \
     --min-instances 0 --max-instances 1 --concurrency 8 \
     --timeout 300 \
     --set-secrets GROQ_API_KEY=groq-api-key:latest
   ```

   `--max-instances 1` is what keeps the limits meaning what they say.
   `us-central1` is a free-tier price region and is close to Groq. The first
   deploy asks to create an Artifact Registry repository; answer yes. It
   prints the service URL (`https://nabil-rag-….run.app`).
8. **Turn off the request log**, which records each visitor's IP:
   **Logging → Log Router → `_Default` sink → ⋮ → Edit sink → Choose logs to
   filter out → Add exclusion**, name `no-request-ips`, filter:

   ```
   resource.type="cloud_run_revision"
   log_id("run.googleapis.com/requests")
   ```

   Update sink.
9. Do the checks under "After deploying". Instances scale to zero when idle;
   the first question after that waits for a cold start (loading torch and
   both models).

## Path C — a free host with no card (not recommended)

Free tiers that need no card currently give **512 MB and about 0.1 vCPU**
(Render's free web service; Koyeb's free instance, whose availability to new
accounts is uncertain in 2026). The server with torch peaks at **827 MB** on
the frozen 50, so it does not fit.

An ONNX runtime (fastembed, no torch) was tested as the alternative, without
switching to it:

- **Retrieval is identical on the frozen 46** — same candidate pools, same
  top 5 in the same order for every question (50/50 counting the four
  unanswerable). The worst reranker score difference is 1.0 × 10⁻⁵; query
  vectors agree to a cosine of 0.99999996.
- Memory depends on the reranker's batch size: peak **1,114 MB** at fastembed's
  default of 64, **393 MB at batch 2** — under 512 MB, with little room for
  the web server around it.
- Speed is the problem. On one full laptop core, ONNX retrieval at batch 2
  takes a median **1.6 s**. A 0.1-vCPU instance would make that something
  like 15 s or more, giving back most of what the hosted model bought.

So this path exists, but would trade the demo's speed for a free host.

---

## After deploying

1. Open `/health`. It should show `"model": "groq:openai/gpt-oss-120b"`, the
   chunk count, and `"limits"` with today's site totals.
2. Ask one question on the page. It should answer in a few seconds, with
   citation chips.
3. **The per-visitor limit sees real visitors.** The server trusts one proxy
   in front of it (`TRUSTED_PROXY_HOPS=1`). Check that is right for the host:
   - Ask 5 questions within a minute from one browser: the 5th must be refused
     with "That's a lot of questions in a minute". (If it isn't, the server is
     reading an address the visitor can forge; increase the hop count.)
   - Then ask from a phone on mobile data: it must still be answered. (If it
     is refused, every visitor looks like the proxy; decrease the hop count.)
   Set it with `--update-env-vars TRUSTED_PROXY_HOPS=N` (Cloud Run) or a
   Space variable of that name (Hugging Face).
4. Keep an eye on Groq's console → Usage for the first days, against the
   budget above.

## Measured

The image as built from this Dockerfile, run locally as `linux/amd64`
(emulated on an ARM laptop, so its timings are not a host's):

| | |
|---|---:|
| image size | 611 MB |
| ready after start (embedder + reranker loaded) | ~21 s |
| memory after start | 469 MiB |
| memory after questions | 554 MiB |
| peak (cgroup `memory.peak`, includes file cache) | 712 MiB |
| access-log lines carrying an IP | 0 |
| `.env` in the image / key in its environment | no / no |

So 1 GiB would hold it; 2 GiB leaves room. Details and the ONNX comparison
are in [EXPERIMENTS.md](EXPERIMENTS.md#deployment-preparation).
