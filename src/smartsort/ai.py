"""Optional AI classifier for files the extension rules cannot place.

Only the file name and the first few hundred characters of text files are sent to the
model, and only when the user passes --ai. Without an API key or the optional
`anthropic` package, everything falls back to rules and nothing leaves the machine.
"""

from __future__ import annotations

import os
from pathlib import Path
from typing import Callable, Optional

# A classifier takes a file and the allowed category names, and returns a category or None.
Classifier = Callable[[Path, list[str]], Optional[str]]

MODEL = "claude-haiku-5-5"
SNIPPET_CHARS = 500
TEXT_SUFFIXES = {"", ".txt", ".md", ".log", ".cfg", ".ini"}


def _snippet(path: Path) -> str:
    """Read a short text preview, or an empty string for non-text/unreadable files."""
    if path.suffix.lower() not in TEXT_SUFFIXES:
        return ""
    try:
        return path.read_text(encoding="utf-8", errors="ignore")[:SNIPPET_CHARS]
    except OSError:
        return ""


def build_prompt(path: Path, categories: list[str]) -> str:
    options = ", ".join(categories)
    return (
        "You sort files into folders. Pick exactly one category from this list: "
        f"{options}.\n"
        f"File name: {path.name}\n"
        f"Preview: {_snippet(path)!r}\n"
        "Answer with the category name only."
    )


def parse_answer(answer: str, categories: list[str]) -> str | None:
    """Accept the model's reply only if it is one of the allowed categories."""
    cleaned = answer.strip().strip(".").strip()
    lookup = {c.lower(): c for c in categories}
    return lookup.get(cleaned.lower())


def make_ai_classifier() -> Classifier | None:
    """Build a Claude-backed classifier, or return None if AI is not available."""
    if not os.environ.get("ANTHROPIC_API_KEY"):
        return None
    try:
        import anthropic
    except ImportError:
        return None

    client = anthropic.Anthropic()

    def classify(path: Path, categories: list[str]) -> str | None:
        try:
            response = client.messages.create(
                model=MODEL,
                max_tokens=20,
                messages=[{"role": "user", "content": build_prompt(path, categories)}],
            )
            return parse_answer(response.content[0].text, categories)
        except Exception:  # network/API problems must never break the sort
            return None

    return classify
