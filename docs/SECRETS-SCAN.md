# Secrets scan before making the repository public

Run on 2026-12-07 over the full history: **63 commits, both refs** (`main`,
`origin/main`).

## Result: nothing found

| check | result |
|---|---|
| `.env` added in any commit, any branch | **never** — `git log --all --full-history --diff-filter=A -- .env "*.env"` returns nothing |
| `.env` ignored | yes, `.gitignore:28`; no `.env` exists on disk either |
| `sk-…`, `sk-ant-…` | 0 |
| `Bearer <token>`, `ghp_…`, `hf_…`, `AKIA…`, `-----BEGIN … PRIVATE KEY` | 0 |
| `ANTHROPIC_API_KEY = "…"`, `api_key: "…"` with a value | 0 |
| long opaque strings after `=` or `:` in code | only `cross-encoder/ms-marco-MiniLM-L-6-v2`, a model name |

## What the soft keyword matches are

Searching for the words rather than the shapes returns plenty, and every one
is a name or ordinary prose, never a value:

- **`ANTHROPIC`, `API_KEY`, `credential`** — `answer.py`'s provider switch and
  `load_local_key()`, which reads `ANTHROPIC_API_KEY` from a gitignored
  `.env` if present, plus README text about the model comparison being
  blocked *because* no key was available.
- **`token`** — token counts and prices (`MAX_TOKENS`, `input_tokens`,
  "per-token cost") and the tokenizer.
- **`password`, `token`** in `data/` — the bank's own public page text, e.g.
  "You will receive a 6-digit registration token as SMS", "MobiToken",
  "Login Password". This is crawled corpus content.

## Method

```bash
git rev-list --all | xargs git grep -I -n -E "<pattern>"      # every commit tree
git log --all --full-history --diff-filter=A --name-only -- .env "*.env"
```

Scanning every commit's tree rather than only `HEAD` is the point: a key
committed once and deleted later would still be in the history, and
`git grep HEAD` would not see it.
