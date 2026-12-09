"""
Unit tests for the deterministic parts: extraction, chunking, citations.

No model, no Ollama, no network. These are the pieces whose bugs were
invisible in the end-to-end numbers -- every case below is either a rule the
project relies on or a bug that actually shipped and was caught later by
diffing a corpus or hand-checking an answer.

    pytest tests/test_units.py
"""

import os
import sys

import pytest
from bs4 import BeautifulSoup

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import answer as pipeline                                        # noqa: E402
import chunk as chunker                                          # noqa: E402
import crawl                                                     # noqa: E402
from display import clean_snippet                               # noqa: E402


def extract_body(html):
    return crawl.extract(f"<html><body>{html}</body></html>")[1]


# --- the extractor: lists -----------------------------------------------------

def test_list_items_get_markers_and_nesting_is_indented():
    text = extract_body("""
      <p>How To Apply</p>
      <ul>
        <li>Open an account online</li>
        <li>Visit your nearest branch
          <ul><li>Print the form</li><li>Submit it</li></ul>
        </li>
      </ul>""")
    assert "- Open an account online" in text
    assert "- Visit your nearest branch" in text
    assert "  - Print the form" in text, text
    assert "  - Submit it" in text


def test_ordered_list_items_are_numbered():
    text = extract_body("<ol><li>First</li><li>Second</li><li>Third</li></ol>")
    assert "1. First" in text and "2. Second" in text and "3. Third" in text


def test_inline_tags_do_not_split_an_item():
    """get_text() put every fragment on its own line, so an item containing a
    link arrived as two lines and stopped looking like one item."""
    text = extract_body(
        "<ul><li>Contact the <a href='/x'>Customer Service representative</a>"
        " today</li></ul>")
    assert "- Contact the Customer Service representative today" in text


def test_text_inside_a_list_but_outside_any_item_survives():
    """Shipped bug: render_list iterated the <li>s only, so nabil-gen-alpha's
    footnote -- which sits directly in the <ul> -- was deleted."""
    text = extract_body(
        "<ul><li>Debit Card: Available*</li>*Card issued to the guardian</ul>")
    assert "*Card issued to the guardian" in text


def test_html_comments_are_not_page_text():
    """isinstance(node, NavigableString) also matches Comment, which pulled an
    HTML comment into the savings page."""
    assert "hidden" not in extract_body("<p>Visible</p><!-- hidden -->")


# --- the extractor: tables ----------------------------------------------------

def table_rows(html):
    return crawl.table_rows(BeautifulSoup(html, "html.parser").table)


def test_table_row_becomes_one_line_of_cells():
    rows = table_rows("<table><tr><th>Province</th><th>Hours</th></tr>"
                      "<tr><td>Koshi</td><td>09:00 to 13:00</td></tr></table>")
    assert rows[0] == ["Province", "Hours"]
    assert rows[1] == ["Koshi", "09:00 to 13:00"]


def test_rowspan_repeats_down_so_each_row_stands_alone():
    """The business-hours table spans a province over several branch rows;
    flattening lost which hours belonged to which branch."""
    rows = table_rows("<table>"
                      "<tr><td rowspan='2'>Koshi</td><td>Biratnagar</td></tr>"
                      "<tr><td>Itahari</td></tr></table>")
    assert rows == [["Koshi", "Biratnagar"], ["Koshi", "Itahari"]]


def test_colspan_reserves_columns_without_duplicating_the_value():
    """Every rate on /interest-rate is in a colspan=2 cell. Repeating it
    rendered "Nabil General Savings | 2.75 | 2.75" -- two figures where the
    page shows one, in the corpus whose worst bug is a misattributed rate."""
    rows = table_rows("<table><tr><th>Product</th><th>Rate</th><th></th></tr>"
                      "<tr><td>Nabil General Savings</td>"
                      "<td colspan='2'>2.75</td></tr></table>")
    assert rows[1] == ["Nabil General Savings", "2.75"]


# --- the chunker: tables ------------------------------------------------------

def test_a_table_is_never_split_mid_row():
    rows = "\n".join(f"Product {i} | {i}.75" for i in range(60))
    for piece in chunker.chunk_text(f"Rates\n{rows}"):
        for line in piece.splitlines():
            if "Product" in line:
                assert " | " in line, line


def test_every_table_chunk_repeats_the_header_and_heading():
    rows = "\n".join(f"Product {i} | {i}.75" for i in range(60))
    pieces = [p for p in chunker.chunk_text(f"Interest Rates\nProduct | Rate\n{rows}")
              if "Product " in p]
    assert len(pieces) > 1, "the table should need more than one chunk"
    for piece in pieces:
        assert piece.startswith("Interest Rates\nProduct | Rate"), piece[:80]


# --- the chunker: lists -------------------------------------------------------

SAVINGS = """How To Apply
To open a General Savings account, you just have to follow either of the procedures mentioned below:
- Open an account online ( Click here )
- Visit your nearest Nabil Bank branch and contact the Customer Service representative
- Download application form ( Account Opening Form (individuals) .
  - Print and complete the application form
  - Submit the form and the required documents at any of our branches"""


def test_a_list_stays_with_its_heading_and_its_sub_steps():
    """The shipped bug behind demo-v1: the sub-steps landed in the next chunk,
    so "follow the steps provided [1]" pointed at nothing."""
    whole = [p for p in chunker.chunk_text(SAVINGS) if "How To Apply" in p]
    assert len(whole) == 1
    piece = whole[0]
    assert "either of the procedures" in piece
    assert "- Open an account online" in piece
    assert "  - Print and complete the application form" in piece
    assert "  - Submit the form and the required documents" in piece


def test_a_long_list_splits_between_top_level_items_with_the_heading_repeated():
    """Note the chunker also prepends a 150-char overlap tail to each chunk
    after the first, so a piece need not *begin* with the heading -- but every
    piece must contain it, and no item may be cut in half."""
    items = [f"- Step {i:02d}: " + "word " * 25 for i in range(20)]
    pieces = [p for p in chunker.chunk_text("How to apply\n" + "\n".join(items))
              if "Step " in p]
    assert len(pieces) > 1, "this list should need more than one chunk"
    for piece in pieces:
        assert "How to apply" in piece, piece[:60]
    for item in items:                       # every item survives intact
        assert any(item in piece for piece in pieces), item[:40]


def test_a_nested_sub_list_never_leaves_its_parent_item():
    """Every item keeps its sub-steps in at least one chunk.

    Stated that way rather than "no chunk holds an orphaned sub-step",
    because the packer prepends a 150-char overlap tail and that tail can cut
    an item's own line in half -- the sub-steps then sit under a truncated
    parent line in the *copy*, while the authoritative placement one chunk
    earlier is intact. Labels are zero-padded: "of 1" is a substring of
    "of 11", which made an earlier version of this test fail on its own
    string matching rather than on the chunker.
    """
    items = []
    for i in range(12):
        items.append(f"- Option {i:02d}: " + "word " * 20)
        items.append(f"  - sub-step A of {i:02d}")
        items.append(f"  - sub-step B of {i:02d}")
    pieces = chunker.chunk_text("Choices\n" + "\n".join(items))
    for i in range(12):
        together = [p for p in pieces
                    if f"- Option {i:02d}:" in p
                    and f"  - sub-step A of {i:02d}" in p
                    and f"  - sub-step B of {i:02d}" in p]
        assert together, f"no chunk holds Option {i:02d} with both its sub-steps"


def test_pages_without_lists_or_tables_are_unaffected():
    prose = "Nabil Bank. " * 200
    assert chunker.chunk_text(prose) == chunker.prose_chunks(prose)


# --- citations ----------------------------------------------------------------

HITS = [(0.9, {"url": f"https://www.nabilbank.com/p{i}", "title": "t", "text": "x"})
        for i in range(1, 6)]


@pytest.mark.parametrize("written,expected", [
    ("The fee is NPR 200 [1].", "The fee is NPR 200 [1]."),
    ("Both apply [2][4].", "Both apply [2][4]."),
    ("Rates differ [2, 3].", "Rates differ [2][3]."),
    ("Closing time is 4 PM [source: passage 3].", "Closing time is 4 PM [3]."),
    ("According to passage 4 you need ID.", "According to [4] you need ID."),
    ("See passages 2 and 3.", "See [2][3]."),
    ("[Passage 5] says so.", "[5] says so."),
    # gpt-oss on Groq: full-width brackets, sometimes with a locator
    ("The fee is NPR 200【1】.", "The fee is NPR 200[1]."),
    ("Within 1 hour【1】【2】.", "Within 1 hour[1][2]."),
    ("Collateral-free【4†L3-L5】.", "Collateral-free[4]."),
    ("Both【2、3】.", "Both[2][3]."),
])
def test_citation_variants_normalise_to_bracketed_numbers(written, expected):
    assert pipeline.normalise_citations(written) == expected


def test_citation_numbers_map_to_the_matching_passage_url():
    _, mapping, sources, bad = pipeline.map_citations("a [1] b [3]", HITS)
    assert mapping == {1: "https://www.nabilbank.com/p1",
                       3: "https://www.nabilbank.com/p3"}
    assert sources == ["https://www.nabilbank.com/p1",
                       "https://www.nabilbank.com/p3"]
    assert bad == []


def test_an_out_of_range_number_is_flagged_and_never_resolved():
    """Resolving [6] to whatever sits in slot 6, or dropping it silently,
    would turn an error the reader can see into one they cannot."""
    text, mapping, sources, bad = pipeline.map_citations("limit is 1 lakh [6].", HITS)
    assert bad == [6]
    assert mapping == {} and sources == []
    assert "[6]" in text


def test_valid_and_invalid_numbers_in_one_sentence():
    _, mapping, sources, bad = pipeline.map_citations("mixed [2] and [9].", HITS)
    assert sorted(mapping) == [2] and bad == [9]


def test_an_answer_citing_nothing_yields_no_sources():
    text, mapping, sources, bad = pipeline.map_citations("No citation here.", HITS)
    assert (mapping, sources, bad) == ({}, [], [])


# --- source-card snippets (display only) -------------------------------------

NL = "\n"


def test_a_heading_the_next_line_repeats_is_dropped():
    """The extractor emits "Nabil Instant Gold Loan" then "Nabil Instant Gold
    Loan provides...", which a card shows as a stutter."""
    text = "Nabil Instant Gold Loan" + NL + "Nabil Instant Gold Loan provides funds."
    assert clean_snippet(text) == "Nabil Instant Gold Loan provides funds."


def test_a_heading_that_is_the_subject_of_the_next_line_is_kept():
    """Caught while writing this: the Dhukka page splits its first sentence
    across two lines, and dropping the 'title' line left a snippet starting
    "is a convenient gold loan facility" -- a sentence with no subject."""
    text = ("Nabil Dhukka Sun Kharid Karja" + NL + "Nabil Dhukka Sun Kharid Karja"
            + NL + "is a convenient gold loan facility.")
    got = clean_snippet(text, title="Loan to Buy Gold - Nabil Dhukka Sun Kharid Karja")
    assert got == "Nabil Dhukka Sun Kharid Karja is a convenient gold loan facility."


def test_navigation_lines_and_parenthesised_links_are_stripped():
    text = ("Open an account online ( Click here )" + NL + "Learn More" + NL
            + "Quick View" + NL + "The fee is NPR 200.")
    assert clean_snippet(text) == "Open an account online The fee is NPR 200."


def test_navigation_words_mid_sentence_are_left_alone():
    """Cutting "click here" out of a sentence breaks it."""
    text = "To apply, please click here and fill the form."
    assert clean_snippet(text) == text


def test_snippets_are_cut_to_length_with_an_ellipsis():
    got = clean_snippet("word " * 100, limit=40)
    assert len(got) == 41 and got.endswith("…")


# --- the Groq provider: rate limits, without touching the network -----------

class FakeResponse:
    def __init__(self, status, body=None, headers=None):
        self.status_code = status
        self.ok = 200 <= status < 300
        self._body = body or {}
        self.headers = headers or {}
        self.text = str(self._body)

    def json(self):
        return self._body


OK_BODY = {"choices": [{"message": {"content": '{"answers_question": true, '
                                               '"reason": "r"}'}}],
           "usage": {"prompt_tokens": 1200, "completion_tokens": 60}}
FAKE_KEY = "gsk_test_value_that_must_never_be_printed"


@pytest.fixture
def groq(monkeypatch):
    """call_groq with a fake key, no sleeping, and a scripted requests.post."""
    import requests
    monkeypatch.setenv("GROQ_API_KEY", FAKE_KEY)
    monkeypatch.setattr(pipeline.time, "sleep", lambda s: None)
    pipeline._groq_budget.update(remaining_tokens=None, reset_at=0.0)
    calls = []

    def script(*responses):
        queue = list(responses)

        def post(url, json=None, headers=None, timeout=None):
            calls.append({"json": json, "headers": headers})
            return queue.pop(0)
        monkeypatch.setattr(requests, "post", post)
        return calls
    return script


def test_a_per_minute_429_is_waited_out_and_retried(groq):
    calls = groq(FakeResponse(429, {"error": {"message": "TPM limit"}},
                              {"retry-after": "3"}),
                 FakeResponse(200, OK_BODY))
    text, usage, _ = pipeline.call_groq("openai/gpt-oss-20b", "s", "p")
    assert "answers_question" in text
    assert (usage.input_tokens, usage.output_tokens) == (1200, 60)
    assert len(calls) == 2


def test_a_daily_429_stops_with_groqs_own_explanation_and_no_key(groq):
    groq(FakeResponse(429, {"error": {"message": "Rate limit reached on "
                                      "tokens per day (TPD): Limit 200000"}},
                      {"retry-after": "3600"}))
    with pytest.raises(pipeline.RateLimited) as info:
        pipeline.call_groq("openai/gpt-oss-120b", "s", "p")
    message = str(info.value)
    assert "tokens per day" in message and "60 min" in message
    assert FAKE_KEY not in message


def test_a_schema_is_sent_as_strict_json_schema(groq):
    calls = groq(FakeResponse(200, OK_BODY))
    pipeline.call_groq("m", "s", "p", schema=pipeline.GATE_SCHEMA, max_tokens=1024)
    sent = calls[0]["json"]
    assert sent["response_format"]["type"] == "json_schema"
    assert sent["response_format"]["json_schema"]["strict"] is True
    assert sent["temperature"] == 0 and sent["max_completion_tokens"] == 1024


def test_a_missing_key_names_the_variable_not_a_value(monkeypatch):
    monkeypatch.delenv("GROQ_API_KEY", raising=False)
    with pytest.raises(RuntimeError, match="GROQ_API_KEY is not set"):
        pipeline.call_groq("m", "s", "p")


def test_other_http_errors_report_groqs_message_without_the_key(groq):
    groq(FakeResponse(400, {"error": {"message": "Failed to generate JSON"}}))
    with pytest.raises(RuntimeError) as info:
        pipeline.call_groq("qwen/qwen3.8-27b", "s", "p")
    assert "Failed to generate JSON" in str(info.value)
    assert FAKE_KEY not in str(info.value)


def test_a_server_side_schema_failure_becomes_a_counted_abstention(groq, monkeypatch):
    """Groq validates strict JSON itself and answers 400. That is the same
    event as a local parse failure, so the gate abstains and counts it."""
    groq(FakeResponse(400, {"error": {"message": "Failed to validate JSON.",
                                      "code": "json_validate_failed",
                                      "failed_generation": '{"answers_question": "yes"'}}))
    monkeypatch.setattr(pipeline, "MODEL", "groq:openai/gpt-oss-20b")
    verdict, _, _ = pipeline.gate("q", "passages")
    assert verdict["answers_question"] is False
    assert verdict["parse_failed"] is True
    assert verdict["raw"].startswith('{"answers_question"')


# --- Model selection -----------------------------------------------------------

def _model_in_fresh_process(env_value):
    import subprocess
    import sys
    env = {k: v for k, v in os.environ.items() if k != "NABIL_MODEL"}
    if env_value is not None:
        env["NABIL_MODEL"] = env_value
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    out = subprocess.run(
        [sys.executable, "-c",
         "import answer; print(answer.MODEL); print(answer.DEFAULT_MODEL)"],
        cwd=root, env=env, capture_output=True, text=True, check=True)
    return out.stdout.split()


def test_default_model_is_the_hosted_one():
    model, default = _model_in_fresh_process(None)
    assert model == default == "groq:openai/gpt-oss-120b"


def test_nabil_model_selects_the_local_model():
    model, default = _model_in_fresh_process("ollama:qwen2.5:7b")
    assert model == "ollama:qwen2.5:7b"
    assert default == "groq:openai/gpt-oss-120b"


def test_blank_nabil_model_falls_back_to_the_default():
    model, _ = _model_in_fresh_process("  ")
    assert model == "groq:openai/gpt-oss-120b"


def test_reference_results_file_stays_with_the_local_model():
    # judge.py and numeric_check.py read data/answer_results.json as the
    # local run; moving the default must not let another model overwrite it
    assert pipeline.REFERENCE_RUN_MODEL == "ollama:qwen2.5:7b"


@pytest.mark.parametrize("model, label", [
    ("groq:openai/gpt-oss-120b", "gpt-oss-120b, hosted on Groq"),
    ("ollama:qwen2.5:7b", "qwen2.5:7b, running locally"),
])
def test_describe_model(model, label):
    assert pipeline.describe_model(model) == label
