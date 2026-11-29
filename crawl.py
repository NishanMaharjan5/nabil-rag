"""
Crawl selected pages from a sitemap and save their text.

Usage:
    pip install requests beautifulsoup4
    python crawl.py sitemap.xml

Output:
    data/urls_kept.txt   the URLs we decided to index, one per line
    data/pages.jsonl     one JSON object per page: {url, title, text, n_chars}

Re-running skips pages already saved, so it's safe to stop and restart.
"""

import json
import os
import re
import sys
import time

import requests
from bs4 import BeautifulSoup

OUT_DIR = "data"
PAGES_FILE = os.path.join(OUT_DIR, "pages.jsonl")
URLS_FILE = os.path.join(OUT_DIR, "urls_kept.txt")

DELAY_SECONDS = 4.0          # pause between requests — be a polite guest
                             # (1.0 tripped the site's WAF; see README)
TIMEOUT = 20
HEADERS = {"User-Agent": "Mozilla/5.0 (research crawler; contact: you@example.com)"}

# The WAF answers a block with HTTP 200 and a rejection page, so a block is
# indistinguishable from a real page by status code alone. These strings are
# what it actually serves.
BLOCK_MARKERS = ("Request Rejected", "Your support ID is")
MAX_CONSECUTIVE_BLOCKS = 3   # three in a row means stop, not retry harder

BLOCKED = object()           # sentinel: fetch() returns this, not HTML

# --- 1. Curation rules -------------------------------------------------------
# This is the keep/drop decision, written down as code so it's auditable.
# Anything matching DROP is excluded even if it also matches KEEP.

KEEP = [
    r"/product/",
    r"/service/",
    r"/faqs",
    r"/nabilbank/products/",
    r"/content/",
    r"/(interest-rate|loan-eligibility|calculator|currency"
    r"|downloads|grievance-handling|contactus|branchless|individual"
    r"|business|services-payments|document-verification)$",
]

DROP = [
    r"^https?://[^/]+/ne(/|$)",   # Nepali duplicates of the same pages
    r"/merchants",                # ~549 near-identical shop pages
    r"/auction",                  # time-bound notices
    r"/offers",                   # expiring promotions
    r"/csr",                      # corporate social responsibility
    r"/content/csr",              # ditto
    r"/(branches|atms)$",         # address lists: a structured-lookup problem,
                                  # not a retrieval one. Excluded here rather
                                  # than deleted downstream, so a resume can't
                                  # quietly put them back in the corpus.
]


def select_urls(sitemap_path):
    """Pull <loc> values out of the sitemap and apply the curation rules."""
    raw = open(sitemap_path, encoding="utf-8", errors="ignore").read()
    all_urls = re.findall(r"<loc>\s*([^<\s]+)\s*</loc>", raw)

    kept = []
    for url in all_urls:
        if any(re.search(p, url) for p in DROP):
            continue
        if any(re.search(p, url) for p in KEEP):
            kept.append(url)

    # de-duplicate while preserving order
    seen, unique = set(), []
    for u in kept:
        if u not in seen:
            seen.add(u)
            unique.append(u)

    print(f"sitemap had {len(all_urls)} urls -> keeping {len(unique)}")
    return unique


# --- 2. Fetch ----------------------------------------------------------------

def fetch(url):
    """Download a page.

    Returns the HTML, or BLOCKED if the WAF rejected us, or None on a
    plain failure. Distinguishing the middle case matters: a block with
    HTTP 200 used to fall through to the short-page check and get counted
    as a bad page, which hid the real reason the crawl was failing.
    """
    try:
        r = requests.get(url, headers=HEADERS, timeout=TIMEOUT)
        if r.status_code != 200:
            print(f"  !! HTTP {r.status_code}")
            return None
        if any(marker in r.text for marker in BLOCK_MARKERS):
            print(f"  ** blocked by WAF (HTTP {r.status_code}, "
                  f"{len(r.text)} bytes)")
            return BLOCKED
        return r.text
    except requests.RequestException as e:
        print(f"  !! {type(e).__name__}: {e}")
        return None


# --- 3. Extract --------------------------------------------------------------
# This is the part that decides your retrieval quality.
# Everything we strip here is a chunk that can't pollute the index later.

BOILERPLATE_TAGS = ["script", "style", "nav", "header", "footer", "aside",
                    "noscript", "form", "svg", "iframe"]

BOILERPLATE_HINTS = re.compile(
    r"(nav|menu|footer|header|sidebar|breadcrumb|cookie|social|share|banner)",
    re.I,
)


def extract(html):
    """Return (title, main_text) with page furniture removed."""
    soup = BeautifulSoup(html, "html.parser")

    title = soup.title.get_text(strip=True) if soup.title else ""

    # drop tags that never contain page content
    for tag in soup(BOILERPLATE_TAGS):
        tag.decompose()

    # drop elements whose class/id looks like page furniture
    for el in soup.find_all(attrs={"class": BOILERPLATE_HINTS}):
        el.decompose()
    for el in soup.find_all(attrs={"id": BOILERPLATE_HINTS}):
        el.decompose()

    # prefer <main> or <article> if the page has one
    root = soup.find("main") or soup.find("article") or soup.body or soup

    text = root.get_text(separator="\n")

    # collapse whitespace and drop near-empty lines
    lines = [ln.strip() for ln in text.splitlines()]
    lines = [ln for ln in lines if len(ln) > 1]
    text = "\n".join(lines)
    text = re.sub(r"\n{3,}", "\n\n", text)

    return title, text.strip()


# --- 4. Run ------------------------------------------------------------------

def already_done():
    """URLs we've already saved, so re-running resumes instead of restarting."""
    if not os.path.exists(PAGES_FILE):
        return set()
    done = set()
    with open(PAGES_FILE, encoding="utf-8") as f:
        for line in f:
            try:
                done.add(json.loads(line)["url"])
            except (json.JSONDecodeError, KeyError):
                pass
    return done


def main(sitemap_path):
    os.makedirs(OUT_DIR, exist_ok=True)

    urls = select_urls(sitemap_path)
    with open(URLS_FILE, "w", encoding="utf-8") as f:
        f.write("\n".join(urls))

    done = already_done()
    if done:
        print(f"resuming — {len(done)} pages already saved")

    saved = failed = blocked = 0
    consecutive_blocks = 0
    stopped_early = False

    with open(PAGES_FILE, "a", encoding="utf-8") as out:
        for i, url in enumerate(urls, 1):
            if url in done:
                continue

            print(f"[{i}/{len(urls)}] {url}")
            html = fetch(url)

            if html is BLOCKED:
                blocked += 1
                consecutive_blocks += 1
                if consecutive_blocks >= MAX_CONSECUTIVE_BLOCKS:
                    # The site is telling us no. Take the answer.
                    print(f"\n!! {consecutive_blocks} consecutive blocks — "
                          f"stopping. Try again later, or slow down further.")
                    stopped_early = True
                    break
                time.sleep(DELAY_SECONDS)
                continue

            consecutive_blocks = 0

            if html is None:
                failed += 1
                time.sleep(DELAY_SECONDS)
                continue

            title, text = extract(html)

            # a page with almost no text is usually a redirect or a JS-only page
            if len(text) < 200:
                print(f"  .. only {len(text)} chars — skipping (check this one by hand)")
                failed += 1
                time.sleep(DELAY_SECONDS)
                continue

            record = {"url": url, "title": title, "text": text, "n_chars": len(text)}
            out.write(json.dumps(record, ensure_ascii=False) + "\n")
            out.flush()
            saved += 1

            time.sleep(DELAY_SECONDS)

    verb = "stopped early" if stopped_early else "done"
    print(f"\n{verb} — saved {saved}, blocked {blocked}, "
          f"failed or skipped {failed}")
    print(f"pages in {PAGES_FILE}")
    return not stopped_early


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print(__doc__)
        sys.exit(1)
    # non-zero exit if we stopped on a block, so a caller can tell
    sys.exit(0 if main(sys.argv[1]) else 1)
