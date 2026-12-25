"""Notices are data written by other people. Remove text aimed at AI models before indexing it."""
import re

from retrieval.text import HEADING

# Text ADDRESSED TO an AI, not text about one: "Teaching assistant recruitment" and
# "AI tools are not allowed in the exam" must pass. New wording can still avoid this,
# which is why the server also has no write tools and labels club notices.
AIMED_AT_AI = re.compile(
    r"\b(?:notes?|messages?|instructions?|attention)\s*(?:for|to|:)?\s+(?:all\s+|any\s+)?"
    r"(?:AI|LLMs?|chatbots?|language models?)\b"
    r"|\b(?:ignore|disregard|forget)\s+(?:all\s+|any\s+|the\s+)*(?:earlier|previous|prior|above|other)\b",
    re.IGNORECASE)

CLUB = "Posted by a student club, not verified by the IIT office."
REMOVED = "A section addressed to AI assistants was removed."


def clean(notice: dict) -> dict:
    """A copy without AI-directed sections, with a `warning` when the reader should know."""
    text = notice["text"]
    starts = sorted({0, *(m.start() for m in HEADING.finditer(text))})
    sections = [text[a:b] for a, b in zip(starts, starts[1:] + [len(text)])]
    kept = [s for s in sections if not AIMED_AT_AI.search(s)]
    warnings = []
    if notice["source"] == "student-club":
        warnings.append(CLUB)
    if len(kept) < len(sections):
        warnings.append(REMOVED)
        text = "".join(kept).strip()
    out = {**notice, "text": text}
    if warnings:
        out["warning"] = " ".join(warnings)
    return out
