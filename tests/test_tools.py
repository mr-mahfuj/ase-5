"""What each tool returns and says."""
from helpers import call, rows, text, with_client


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


def test_descriptions_point_to_each_other_and_hide_the_role():
    tools = {t.name: t for t in with_client(lambda c: c.list_tools()).tools}
    assert set(tools) == {"search_notices", "get_notice"}
    assert "get_notice" in tools["search_notices"].description
    assert "search_notices" in tools["get_notice"].description
    assert set(tools["search_notices"].input_schema["properties"]) == {"query", "max_results"}
    assert all(t.annotations.read_only_hint for t in tools.values())


def test_errors_say_what_is_allowed():
    r = call("search_notices", {"query": "midterm", "max_results": 50})
    assert r.is_error and "1 to 20" in text(r) and "50" in text(r)
    r = call("search_notices", {"query": "  "})
    assert r.is_error and "keywords" in text(r)
