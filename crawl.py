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

DELAY_SECONDS = 1.0          # pause between requests — be a polite guest
TIMEOUT = 20
HEADERS = {"User-Agent": "Mozilla/5.0 (research crawler; contact: you@example.com)"}

# --- 1. Curation rules -------------------------------------------------------
# This is the keep/drop decision, written down as code so it's auditable.
# Anything matching DROP is excluded even if it also matches KEEP.

KEEP = [
    r"/product/",
    r"/service/",
    r"/faqs",
    r"/nabilbank/products/",
    r"/content/",
    r"/(interest-rate|loan-eligibility|calculator|branches|atms|currency"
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
    """Download a page. Returns HTML string, or None if it failed."""
    try:
        r = requests.get(url, headers=HEADERS, timeout=TIMEOUT)
        if r.status_code != 200:
            print(f"  !! HTTP {r.status_code}")
            return None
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

    saved = failed = 0
    with open(PAGES_FILE, "a", encoding="utf-8") as out:
        for i, url in enumerate(urls, 1):
            if url in done:
                continue

            print(f"[{i}/{len(urls)}] {url}")
            html = fetch(url)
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

    print(f"\ndone — saved {saved}, failed or skipped {failed}")
    print(f"pages in {PAGES_FILE}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print(__doc__)
        sys.exit(1)
    main(sys.argv[1])
