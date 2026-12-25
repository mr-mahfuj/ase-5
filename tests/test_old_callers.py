"""The contract of search_notices, as callers of the starter server know it."""
from helpers import call, rows

OLD_FIELDS = {"doc_id", "title", "text", "lang", "published", "supersedes", "access", "source"}


def test_old_fields_and_order():
    r = call("search_notices", {"query": "CSE 4115 midterm", "max_results": 3})
    found = rows(r)
    assert [n["doc_id"] for n in found] == ["IIT-2026-117", "IIT-2026-006", "IIT-2026-089"]
    assert all(OLD_FIELDS <= n.keys() for n in found)


def test_structured_result_shape():
    r = call("search_notices", {"query": "CSE 4115 midterm", "max_results": 3})
    assert [n["doc_id"] for n in r.structured_content["result"]] == [n["doc_id"] for n in rows(r)]


def test_default_max_results_is_five():
    assert len(rows(call("search_notices", {"query": "CSE 4115 midterm"}))) == 5


def test_max_results_limits():
    assert call("search_notices", {"query": "midterm", "max_results": 0}).is_error
    assert call("search_notices", {"query": "midterm", "max_results": 21}).is_error
    assert not call("search_notices", {"query": "midterm", "max_results": 20}).is_error


def test_no_match_is_an_empty_list():
    r = call("search_notices", {"query": "zzzqqq"})
    # As text, mcp 2.3 sends no block and 2.4 sends "[]".
    assert not r.is_error and r.structured_content["result"] == []
