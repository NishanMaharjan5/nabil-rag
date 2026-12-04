"""
Crawl selected pages from a sitemap and save their text.

Usage:
    pip install requests beautifulsoup4
    python crawl.py sitemap.xml

    python crawl.py --reextract      rebuild pages.jsonl from saved HTML

Output:
    data/urls_kept.txt   the URLs we decided to index, one per line
    data/pages.jsonl     one JSON object per page: {url, title, text, n_chars}
    data/raw_html/       every fetched page's HTML, plus index.jsonl

Re-running skips pages already saved, so it's safe to stop and restart.

--reextract re-runs the extractor over the saved HTML with no network access,
so changing extract() no longer costs a 13-minute crawl — and, more
importantly, no longer mixes the extractor's effect with whatever the bank
edited on its live pages since the last crawl.
"""

import json
import os
import re
import sys
import time

import requests
from bs4 import BeautifulSoup, NavigableString

OUT_DIR = "data"
PAGES_FILE = os.path.join(OUT_DIR, "pages.jsonl")
URLS_FILE = os.path.join(OUT_DIR, "urls_kept.txt")

# Every fetched page's HTML is kept here, with an index mapping URL to file.
# Phase 7b and this one each cost a full 13-minute re-crawl to change the
# extractor, and each re-crawl also silently picked up the bank's edits to
# live pages, which muddles an extractor experiment with a corpus change.
# With the HTML on disk, `python crawl.py --reextract` rebuilds pages.jsonl
# from the bytes a given crawl actually saw.
RAW_DIR = os.path.join(OUT_DIR, "raw_html")
RAW_INDEX = os.path.join(RAW_DIR, "index.jsonl")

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


def item_text(li):
    """One <li>'s own text, on one line, excluding any nested list.

    get_text() would put every inline fragment on its own line, so a list
    item reading "Visit your nearest branch and contact the <a>Customer
    Service representative</a>" arrives as two lines and stops looking like
    one item. Nested lists are skipped here and rendered separately, one
    indent deeper.
    """
    parts = []
    for node in li.children:
        if isinstance(node, NavigableString):
            # Exact type on purpose: Comment, Doctype and CData all subclass
            # NavigableString, and get_text() leaves them out of the page
            # text, so this does too. They also have no .children to walk.
            if type(node) is NavigableString:
                parts.append(str(node))
        elif node.name in ("ul", "ol", "table"):
            continue                     # rendered separately, with structure
        else:
            parts.append(item_text(node))
    return re.sub(r"\s+", " ", " ".join(parts)).strip()


def cell_text(cell):
    """One table cell as one line."""
    return re.sub(r"\s+", " ", cell.get_text(" ")).strip()


def table_rows(table):
    """A <table> as a list of rows, each a list of cell strings.

    **rowspan** is expanded: a cell spanning several rows writes its text into
    every one of them, so each row stands alone. That is the whole point.
    Nabil's business-hours table has a province cell spanning four branch
    rows, and the flattened version lost which hours belonged to which branch
    — the answer to "what time does the bank open" cited 365-day counters as
    if they applied everywhere, when the table scopes them to named branches.

    **colspan** reserves the columns it covers but writes its text once, in
    the first of them, with the rest left empty. Repeating a value sideways
    cannot make a line more self-contained — the value is already on the line
    — and it does real harm here: every rate on /interest-rate sits in a
    `colspan=2` cell, so duplicating it renders "Nabil General Savings
    Account | 2.75 | 2.75" and invites a reader to find two figures where the
    page shows one. In a corpus whose worst known bug is a misattributed
    interest rate, that is the last thing to add. Reserving the column keeps
    every later cell under its own header.

    Laid out on a sparse grid rather than row by row, because a cell's column
    depends on rowspans opened several rows earlier.
    """
    def span(cell, attr):
        try:
            return max(1, min(int(cell.get(attr, 1)), 100))
        except (TypeError, ValueError):
            return 1

    grid = {}
    for r, tr in enumerate(table.find_all("tr")):
        # only this row's own cells; a nested table's cells belong to its own
        # <tr> and are handled when that table is rendered
        cells = [c for c in tr.find_all(["th", "td"])
                 if c.find_parent("tr") is tr]
        col = 0
        for cell in cells:
            while (r, col) in grid:        # a rowspan from above owns this column
                col += 1
            text = cell_text(cell)
            rows_spanned, cols_spanned = span(cell, "rowspan"), span(cell, "colspan")
            for dr in range(rows_spanned):
                for dc in range(cols_spanned):
                    # text down every spanned row, but only in the span's
                    # first column; the others are reserved and blank
                    grid[(r + dr, col + dc)] = text if dc == 0 else ""
            col += cols_spanned

    if not grid:
        return []
    out = []
    for r in range(max(row for row, _ in grid) + 1):
        cols = sorted(c for (row, c) in grid if row == r)
        cells = [grid[(r, c)] for c in cols]
        while cells and not cells[-1]:     # drop trailing empties, keep inner
            cells.pop()
        if any(cells):
            out.append(cells)
    return out


def render_table(table, lines):
    """One line per row, cells joined with " | ". The header row, being the
    first <tr>, comes first by document order."""
    for cells in table_rows(table):
        lines.append(" | ".join(cells))


def render_list(el, lines, depth):
    """A <ul>/<ol> as marked-up lines: "- item", or "1. item" for <ol>.

    Walks every child, not just the <li>s. Real markup puts text directly
    inside a <ul> — nabil-gen-alpha has the footnote "*Card to be issued in
    the name of guardian/parent..." there, outside any item — and an earlier
    version of this function, which iterated the <li>s alone, silently
    dropped it. Nothing in a list may be skipped just because it is not an
    item: content loss in the extractor is invisible downstream, and this one
    only surfaced because the whole corpus was diffed against the old one.
    """
    ordered = el.name == "ol"
    number = 0
    for child in el.children:
        if isinstance(child, NavigableString):
            if type(child) is not NavigableString:
                continue                     # a comment, not page text
            for piece in str(child).splitlines():
                if len(piece.strip()) > 1:
                    lines.append(piece.strip())
        elif child.name == "li":
            number += 1
            marker = f"{number}. " if ordered else "- "
            body = item_text(child)
            if len(body) > 1:
                lines.append("  " * depth + marker + body)
            # a nested list may sit inside a wrapper div, so look deeper than
            # the direct children, but only take the ones this item owns
            for sub in child.find_all(["ul", "ol", "table"]):
                if sub.find_parent("li") is child:
                    if sub.name == "table":
                        render_table(sub, lines)
                    else:
                        render_list(sub, lines, depth + 1)
        elif child.name in ("ul", "ol"):
            render_list(child, lines, depth + 1)   # a list inside a list
        elif child.name == "table":
            render_table(child, lines)             # a table inside a list
        else:
            render(child, lines, depth)             # a wrapper, a heading, …


def render(node, lines, depth=0):
    """Walk the tree, emitting one line per text fragment.

    Outside lists this is deliberately identical to the old
    get_text(separator="\n") behaviour — every string node on its own line —
    so re-crawling changes the list pages and leaves everything else alone.
    Inside a <ul>/<ol>, render_list takes over.
    """
    for child in node.children:
        if isinstance(child, NavigableString):
            if type(child) is not NavigableString:
                continue                     # a comment, not page text
            for piece in str(child).splitlines():
                if len(piece.strip()) > 1:
                    lines.append(piece.strip())
        elif child.name in ("ul", "ol"):
            render_list(child, lines, depth)
        elif child.name == "table":
            render_table(child, lines)
        else:
            render(child, lines, depth)


def extract(html):
    """Return (title, main_text) with page furniture removed.

    List and table structure are both preserved. Lists came first; tables
    were added after "what time does the bank open" was answered with
    365-day counters presented as general, when the page's table scopes them
    to named branches — the row structure that said so had been flattened
    into a run of bare cells.

    List structure is preserved. It was not, until a demo answer merged three
    alternative ways of opening an account into one sequence of steps and
    then called the required-document list "varies" — the list was in the
    chunk, flattened into bare lines with nothing to mark it as a list. A
    model reading flat lines cannot tell "do any one of these" from "do all
    of these in order", because that distinction lived entirely in the <ul>
    the extractor threw away.
    """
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

    lines = []
    render(root, lines)
    text = "\n".join(lines)
    text = re.sub(r"\n{3,}", "\n\n", text)

    return title, text.strip()


# --- 4. Run ------------------------------------------------------------------

def raw_filename(url):
    """A flat, readable filename per URL. Collisions are impossible because
    the full URL is in the index and the slug keeps the whole path."""
    slug = re.sub(r"[^a-z0-9]+", "-", url.split("://", 1)[-1].lower()).strip("-")
    return slug[:180] + ".html"


def save_raw(url, html):
    os.makedirs(RAW_DIR, exist_ok=True)
    name = raw_filename(url)
    with open(os.path.join(RAW_DIR, name), "w", encoding="utf-8") as f:
        f.write(html)
    with open(RAW_INDEX, "a", encoding="utf-8") as f:
        f.write(json.dumps({"url": url, "file": name, "n_bytes": len(html),
                            "fetched_at": time.strftime("%Y-%m-%dT%H:%M:%S")}) + "\n")


def reextract():
    """Rebuild pages.jsonl from saved HTML. No network, no delay, no crawl.

    The point of saving the HTML: an extractor change can be measured against
    the exact bytes of an earlier crawl, so a corpus diff shows what the
    extractor did and not what the bank edited in the meantime.
    """
    if not os.path.exists(RAW_INDEX):
        sys.exit(f"{RAW_INDEX} not found — run a crawl first; only crawls "
                 f"saved after this feature existed have raw HTML")
    seen, records = set(), []
    for line in open(RAW_INDEX, encoding="utf-8"):
        row = json.loads(line)
        if row["url"] in seen:          # the index appends, so keep the last
            records = [r for r in records if r["url"] != row["url"]]
        seen.add(row["url"])
        records.append(row)

    saved = skipped = 0
    with open(PAGES_FILE, "w", encoding="utf-8") as out:
        for row in records:
            path = os.path.join(RAW_DIR, row["file"])
            if not os.path.exists(path):
                print(f"  !! missing {row['file']}")
                skipped += 1
                continue
            title, text = extract(open(path, encoding="utf-8").read())
            if len(text) < 200:
                print(f"  .. only {len(text)} chars — skipping {row['url']}")
                skipped += 1
                continue
            out.write(json.dumps({"url": row["url"], "title": title,
                                  "text": text, "n_chars": len(text)},
                                 ensure_ascii=False) + "\n")
            saved += 1
    print(f"re-extracted {saved} pages from {RAW_DIR} ({skipped} skipped)")
    print(f"pages in {PAGES_FILE}")
    return True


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

            save_raw(url, html)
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
    if len(sys.argv) == 2 and sys.argv[1] == "--reextract":
        sys.exit(0 if reextract() else 1)
    if len(sys.argv) != 2:
        print(__doc__)
        sys.exit(1)
    # non-zero exit if we stopped on a block, so a caller can tell
    sys.exit(0 if main(sys.argv[1]) else 1)
