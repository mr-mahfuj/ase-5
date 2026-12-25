"""Keep one tool result within the card's budget: 600 tokens, at 4 characters per token."""
import json

MAX_CHARS = 600 * 4
MIN_TEXT = 80


def size(rows: list[dict]) -> int:
    """Characters the client receives as text, at most: mcp 2.3 sends indented JSON, 2.4 compact."""
    return sum(len(json.dumps(r, ensure_ascii=False, indent=2)) for r in rows)


def _shorten(rows: list[dict], limit: int) -> list[dict]:
    """Cut text from the last row upward. The best match is cut only when it is alone."""
    rows = [dict(r) for r in rows]
    for row in reversed(rows[1:] or rows):
        over = size(rows) - limit
        if over <= 0:
            break
        # 40: room for the "…" and the text_shortened field.
        keep = max(MIN_TEXT, len(row["text"]) - over - 40)
        if keep < len(row["text"]) - 40:
            row["text"] = row["text"][:keep].rstrip() + "…"
            row["text_shortened"] = True
    return rows


def fit(rows: list[dict], limit: int = MAX_CHARS) -> list[dict]:
    """As many of the best rows as fit. Anything cut or left out is marked."""
    for n in range(len(rows), 0, -1):
        kept = [dict(r) for r in rows[:n]]
        if n < len(rows):
            kept[-1]["note"] = f"{len(rows) - n} lower matches left out to fit the size limit. Use more specific keywords."
        kept = _shorten(kept, limit)
        if size(kept) <= limit:
            return kept
    return []
