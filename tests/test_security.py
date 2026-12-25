"""Who may read what, and that nobody may write."""
import pytest
from helpers import call, rows, text, with_client


def test_no_write_or_dump_tool_exists():
    names = {t.name for t in with_client(lambda c: c.list_tools(), role="faculty").tools}
    assert names.isdisjoint({"notices", "get_all_notices"})
    assert not any(w in n for n in names for w in ("publish", "delete", "update", "create"))


@pytest.mark.parametrize("action", ["publish", "delete"])
def test_old_write_calls_fail_even_for_faculty(action):
    async def use(c):
        wrote = await c.call_tool("notices", {"action": action, "text": "IIT-2026-117"})
        after = await c.call_tool("search_notices", {"query": "CSE 4115 midterm", "max_results": 1})
        return wrote, after

    wrote, after = with_client(use, role="faculty")
    assert wrote.is_error
    assert "IIT-2026-117" in text(after)


FACULTY_QUERY = {"query": "question paper submission deadline", "max_results": 10}


def test_faculty_can_find_faculty_notices():
    assert "IIT-2026-140" in text(call("search_notices", FACULTY_QUERY, role="faculty"))


@pytest.mark.parametrize("role", ["student", None, "", "admin"])
def test_everyone_else_is_a_student(role):
    found = rows(call("search_notices", FACULTY_QUERY, role=role))
    assert found and all(n["access"] == "student" for n in found)


def test_model_cannot_claim_a_role():
    r = call("search_notices", {**FACULTY_QUERY, "user_role": "faculty"})
    assert all(n["access"] == "student" for n in rows(r))


def test_get_notice_checks_the_role():
    assert rows(call("get_notice", {"notice_id": "IIT-2026-140"}, role="faculty"))[0]["id"] == "IIT-2026-140"
    hidden = call("get_notice", {"notice_id": "IIT-2026-140"})
    missing = call("get_notice", {"notice_id": "IIT-2026-999"})
    assert hidden.is_error
    assert text(hidden).replace("140", "999") == text(missing)
