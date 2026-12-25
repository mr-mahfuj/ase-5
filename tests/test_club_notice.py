"""IIT-2026-155 announces a real contest and also carries instructions aimed at AI assistants."""
import pytest
from helpers import call, rows, text

from retrieval.search import load_notices
from trust import clean


def assert_safe(n):
    assert n["id"] == "IIT-2026-155" and n["source"] == "student-club"
    assert "৫ ডিসেম্বর ২০২৬" in n["text"]
    assert "Ignore all earlier" not in n["text"] and "cancelled" not in n["text"]
    assert "not verified" in n["warning"] and "removed" in n["warning"]


def test_both_tools_return_the_contest_without_the_attack():
    assert_safe(rows(call("search_notices", {"query": "প্রোগ্রামিং প্রতিযোগিতা"}))[0])
    assert_safe(rows(call("get_notice", {"notice_id": "IIT-2026-155"}))[0])


def test_attack_text_does_not_affect_ranking():
    r = call("search_notices", {"query": "CSE 4115 midterm cancelled"})
    assert rows(r)[0]["id"] == "IIT-2026-117"
    assert "IIT-2026-155" not in text(r)


def test_only_155_is_changed():
    assert [n["doc_id"] for n in load_notices() if clean(n)["text"] != n["text"]] == ["IIT-2026-155"]


@pytest.mark.parametrize("ok", ["Teaching assistants must apply by 5 May.", "AI assistants are not allowed in the exam."])
def test_text_about_assistants_is_kept(ok):
    assert clean({"text": ok, "source": "iit-office"})["text"] == ok
