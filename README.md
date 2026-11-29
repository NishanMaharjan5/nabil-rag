# Nabil Bank RAG

A retrieval system over Nabil Bank's public website. Ask a banking
question, get an answer grounded in their own pages, with a link to
the source.

Built to learn retrieval and evaluation properly — the goal is not a
working chatbot but a measured one.

## Status

- [x] Phase 1 — gather (corpus incomplete; see notes)
- [ ] Phase 2 — chunk
- [ ] Phase 3 — embed and index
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

**`branches` (63k chars) and `atms` (18k chars) are still in the
corpus and shouldn't be.** Address lists are a structured lookup
problem, not a retrieval one, and between them they are 23% of all the
text gathered — enough to distort any chunk-level statistic. Drop them
in Phase 2.
