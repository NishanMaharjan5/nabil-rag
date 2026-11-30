"""
Recover Nabil's FAQ database from the page's embedded JSON payload.

Usage:
    python faq_extract.py

Input:
    data/faqs_raw.html   cached HTML; fetched once if absent
Output:
    data/faqs.jsonl      one record per unique Q&A pair

Why this file exists
--------------------
The /faqs/<category> pages render client-side. The server sends ~1.2 MB of
HTML whose extractable prose is 126 characters of footer, so crawl.py's
text extraction correctly finds nothing. The content arrives instead as a
Next.js flight payload inside <script> tags.

Every /faqs/<category> page ships the same 258 question/answer records —
the whole FAQ database — and filters by category in the browser. So one
request gets everything.

Three structures have to be handled, which is the reason this is a parser
and not a regex:

  1. allCategories[].parent[].questions[]      — questions under a subcategory
  2. allCategories[].faqQuestions.faqQuestion[] — questions directly on a category
  3. answers given as "$2b", a lazy reference resolved from a flight text
     chunk written as `2b:T<hexlen>,<content>`

Miss any one and the recovery is silently partial. Fail loudly instead.
"""

import html as html_lib
import json
import os
import re
import sys

import requests
from bs4 import BeautifulSoup

from crawl import HEADERS, TIMEOUT

SOURCE_URL = "https://www.nabilbank.com/faqs/card"   # any category page will do
RAW_FILE = os.path.join("data", "faqs_raw.html")
OUT_FILE = os.path.join("data", "faqs.jsonl")

# What we cite. Each pair's own category URL is recorded too — see README.
FAQ_URL = "https://www.nabilbank.com/faqs"
CATEGORY_URL = "https://www.nabilbank.com/faqs/{slug}"

PUSH_PREFIX = "self.__next_f.push("
PAYLOAD_KEY = '"allCategories":'

REFERENCE = re.compile(r"^\$([0-9a-zA-Z]+)$")
TEXT_CHUNK = re.compile(r"(?m)^([0-9a-zA-Z]+):T([0-9a-f]+),")

REQUIRED_CATEGORY_KEYS = {"name", "slug", "parent"}
REQUIRED_QUESTION_KEYS = {"id", "question", "answer"}


class PayloadError(RuntimeError):
    """The payload is not shaped the way we expect. Stop; don't guess."""


# --- 1. Get the HTML ---------------------------------------------------------

def load_html():
    if os.path.exists(RAW_FILE):
        print(f"using cached {RAW_FILE}")
        return open(RAW_FILE, encoding="utf-8").read()

    print(f"fetching {SOURCE_URL} (one request)")
    r = requests.get(SOURCE_URL, headers=HEADERS, timeout=TIMEOUT)
    if r.status_code != 200:
        raise PayloadError(f"HTTP {r.status_code} from {SOURCE_URL}")
    os.makedirs(os.path.dirname(RAW_FILE), exist_ok=True)
    open(RAW_FILE, "w", encoding="utf-8").write(r.text)
    return r.text


# --- 2. Reassemble the flight payload ----------------------------------------

def flight_text(page_html):
    """Concatenate the strings Next.js pushes into self.__next_f.

    Each script body is `self.__next_f.push([1,"<chunk>"])`. The argument is
    valid JSON, so json.loads does the unescaping — no hand-rolled unescape.
    """
    parts = []
    for script in BeautifulSoup(page_html, "html.parser")("script"):
        body = script.string or ""
        if not body.startswith(PUSH_PREFIX):
            continue
        arg = json.loads(body[len(PUSH_PREFIX):body.rindex(")")])
        if len(arg) > 1 and isinstance(arg[1], str):
            parts.append(arg[1])

    if not parts:
        raise PayloadError("no self.__next_f.push(...) scripts found — "
                           "the page is no longer a Next.js flight render")
    return "".join(parts)


def text_chunks(flight):
    """Map flight reference id -> text, for answers stored as "$2b".

    A chunk is written `2b:T21c4,<content>` where the hex number is the
    content's length in UTF-8 bytes.
    """
    chunks = {}
    for match in TEXT_CHUNK.finditer(flight):
        key, hexlen = match.group(1), match.group(2)
        start = match.end()
        raw = flight[start:].encode("utf-8")[:int(hexlen, 16)]
        chunks[key] = raw.decode("utf-8", errors="ignore")
    return chunks


def category_array(flight):
    """Parse the allCategories array out of the flight text."""
    key = flight.find(PAYLOAD_KEY)
    if key == -1:
        raise PayloadError(f"{PAYLOAD_KEY} not present in the payload")
    start = flight.index("[", key)
    try:
        categories, _ = json.JSONDecoder().raw_decode(flight[start:])
    except json.JSONDecodeError as e:
        raise PayloadError(f"allCategories is not parseable JSON: {e}") from e
    if not isinstance(categories, list) or not categories:
        raise PayloadError("allCategories is not a non-empty list")
    return categories


# --- 3. Walk it --------------------------------------------------------------

def to_text(raw):
    """HTML fragment from the payload -> plain text."""
    if not raw:
        return ""
    text = BeautifulSoup(html_lib.unescape(raw), "html.parser").get_text(" ")
    text = text.replace("\\r\\n", " ").replace("\\n", " ").replace("\\t", " ")
    text = text.replace("\xa0", " ")
    return re.sub(r"\s+", " ", text).strip()


def resolve(value, chunks, unresolved):
    """Follow a "$2b" reference to its text chunk."""
    if not isinstance(value, str):
        return ""
    ref = REFERENCE.match(value.strip())
    if not ref:
        return value
    key = ref.group(1)
    if key not in chunks:
        unresolved.append(value)
        return ""
    return chunks[key]


def question_sources(category):
    """Both places a category keeps its questions, with the subcategory name."""
    for sub in category["parent"]:
        if "questions" not in sub:
            raise PayloadError(f"subcategory {sub.get('slug')!r} has no "
                               f"'questions' key")
        for q in sub["questions"]:
            yield sub.get("name", ""), q

    direct = category.get("faqQuestions", {})
    if not isinstance(direct, dict):
        raise PayloadError(f"category {category['slug']!r}: faqQuestions is "
                           f"{type(direct).__name__}, expected dict")
    for q in direct.get("faqQuestion", []):
        yield "", q


def pairs_from(categories, chunks):
    """Yield one record per Q&A pair, in payload order."""
    unresolved, skipped = [], 0
    for category in categories:
        missing = REQUIRED_CATEGORY_KEYS - set(category)
        if missing:
            raise PayloadError(f"category missing keys {sorted(missing)}")
        if not isinstance(category["parent"], list):
            raise PayloadError(f"category {category['slug']!r}: 'parent' is "
                               f"{type(category['parent']).__name__}")

        for subcategory, q in question_sources(category):
            missing = REQUIRED_QUESTION_KEYS - set(q)
            if missing:
                raise PayloadError(f"question missing {sorted(missing)}")

            question = to_text(resolve(q["question"], chunks, unresolved))
            answer = to_text(resolve(q["answer"], chunks, unresolved))
            if not question or not answer:
                skipped += 1
                continue
            yield {
                "faq_id": q["id"],
                "question": question,
                "answer": answer,
                "url": FAQ_URL,
                "category": category["name"],
                "category_url": CATEGORY_URL.format(slug=category["slug"]),
                "subcategory": subcategory,
            }

    if unresolved:
        raise PayloadError(f"{len(unresolved)} reference(s) could not be "
                           f"resolved to a text chunk: {unresolved[:5]} — "
                           f"the flight format may have changed")
    if skipped:
        print(f"  (skipped {skipped} pair(s) with an empty question or answer)")


# --- 4. Run ------------------------------------------------------------------

def main():
    flight = flight_text(load_html())
    chunks = text_chunks(flight)
    categories = category_array(flight)
    print(f"parsed {len(categories)} categories, "
          f"{len(chunks)} flight text chunks")

    records = list(pairs_from(categories, chunks))
    print(f"{len(records)} Q&A pairs in the payload")

    # The same question can appear under more than one category; keep the first.
    unique, seen = [], set()
    for record in records:
        fingerprint = record["question"].lower()
        if fingerprint in seen:
            continue
        seen.add(fingerprint)
        unique.append(record)

    if not unique:
        raise PayloadError("parsed the payload but found no usable pairs")

    with open(OUT_FILE, "w", encoding="utf-8") as f:
        for record in unique:
            f.write(json.dumps(record, ensure_ascii=False) + "\n")

    lengths = [len(r["answer"]) for r in unique]
    print(f"{len(unique)} unique pairs "
          f"({len(records) - len(unique)} duplicate questions dropped)")
    print(f"answers: {sum(lengths):,} chars, "
          f"mean {sum(lengths) // len(unique)}, max {max(lengths)}")
    print(f"\nby category:")
    for slug in sorted({r["category_url"].rsplit("/", 1)[1] for r in unique}):
        n = sum(1 for r in unique if r["category_url"].endswith("/" + slug))
        print(f"  {n:>4}  /faqs/{slug}")
    print(f"\nwrote {OUT_FILE}")
    print("\n--- 2 samples ---")
    for r in unique[:2]:
        print(f"\n[{r['faq_id'][:8]}] {r['category']} / {r['subcategory']}")
        print(f"Q: {r['question']}")
        print(f"A: {r['answer'][:200]}")


if __name__ == "__main__":
    try:
        main()
    except PayloadError as e:
        sys.exit(f"\nPAYLOAD ERROR: {e}\n\nThe page structure changed. "
                 f"Re-inspect it; do not guess with a regex.")
