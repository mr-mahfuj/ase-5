"""600 tokens per result, counting 4 characters as 1 token."""
from helpers import rows, with_client

from retrieval.search import load_notices
from server import as_result
from sizing import MAX_CHARS, fit, size
from trust import clean

QUERIES = ["CSE 4115 midterm", "VR headset return", "semester fee deadline", "lab schedule",
           "programming contest", "পরীক্ষার সময়সূচি", "প্রোগ্রামিং প্রতিযোগিতা"]


def wire_size(result):
    return sum(len(c.text) for c in result.content)


def test_every_search_fits():
    async def use(c):
        return [(q, k, await c.call_tool("search_notices", {"query": q, "max_results": k}))
                for q in QUERIES for k in (1, 3, 5, 10, 20)]

    full = {n["doc_id"]: clean(n)["text"] for n in load_notices()}
    for q, k, r in with_client(use, role="faculty"):
        assert 0 < wire_size(r) <= MAX_CHARS, (q, k, wire_size(r))
        found = rows(r)
        assert found[0]["text"] == full[found[0]["id"]], "the best match must stay complete"
        if len(found) < k:
            assert "left out" in found[-1]["note"]
        if k <= 5:
            assert len(found) == k


def test_every_single_notice_fits_unshortened():
    for n in load_notices():
        row = as_result(clean(n))
        assert fit([row]) == [row]


def test_size_never_undercounts_what_the_client_receives():
    r = with_client(lambda c: c.call_tool("search_notices", {"query": "প্রোগ্রামিং প্রতিযোগিতা"}))
    assert size(rows(r)) >= wire_size(r)


def test_fit_does_not_change_its_input():
    row = {"id": "x", "text": "a" * 5000}
    assert size(fit([row, row])) <= MAX_CHARS
    assert len(row["text"]) == 5000 and "text_shortened" not in row
