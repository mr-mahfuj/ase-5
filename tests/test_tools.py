"""What each tool returns and says."""
from helpers import call, rows, text


def test_search_rows_have_id_and_source():
    for n in rows(call("search_notices", {"query": "CSE 4115 midterm"})):
        assert n["id"] == n["doc_id"]
        assert n["source"]


def test_personal_notice_by_search_and_by_id():
    assert rows(call("search_notices", {"query": "return VR headset"}))[0]["id"] == "IIT-2026-205"
    [n] = rows(call("get_notice", {"notice_id": " iit-2026-205 "}))
    assert n["id"] == "IIT-2026-205" and n["source"] == "iit-office"
    assert "15 December 2026" in n["text"]


def test_unknown_id_says_what_to_do():
    r = call("get_notice", {"notice_id": "IIT-2026-999"})
    assert r.is_error and "search_notices" in text(r)
