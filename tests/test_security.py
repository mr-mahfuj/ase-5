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
