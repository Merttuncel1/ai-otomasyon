"""Plan, apply and undo file moves. Nothing is moved unless the caller applies the plan."""

from __future__ import annotations

import json
import shutil
from dataclasses import dataclass
from pathlib import Path

from .ai import Classifier
from .rules import CATEGORIES, FALLBACK, classify_by_extension

LOG_NAME = ".smartsort_log.json"


@dataclass(frozen=True)
class Move:
    source: Path
    destination: Path
    category: str


def _unique_destination(folder: Path, name: str) -> Path:
    """Never overwrite: report.pdf -> report_1.pdf -> report_2.pdf ..."""
    candidate = folder / name
    stem, suffix = Path(name).stem, Path(name).suffix
    counter = 1
    while candidate.exists():
        candidate = folder / f"{stem}_{counter}{suffix}"
        counter += 1
    return candidate


def plan_moves(root: Path, ai_classifier: Classifier | None = None) -> list[Move]:
    """Look at top-level files only and decide where each one should go."""
    categories = list(CATEGORIES) + [FALLBACK]
    moves: list[Move] = []
    taken: set[Path] = set()
    for path in sorted(root.iterdir()):
        if not path.is_file() or path.name.startswith("."):
            continue
        category = classify_by_extension(path)
        if category is None and ai_classifier is not None:
            category = ai_classifier(path, categories)
        category = category or FALLBACK
        destination = _unique_destination(root / category, path.name)
        while destination in taken:  # two files in this plan wanting the same name
            destination = _unique_destination(
                root / category, f"{destination.stem}_x{destination.suffix}"
            )
        taken.add(destination)
        moves.append(Move(path, destination, category))
    return moves


def apply_moves(root: Path, moves: list[Move]) -> None:
    """Move the files and write a log so the run can be undone."""
    done = []
    for move in moves:
        move.destination.parent.mkdir(exist_ok=True)
        shutil.move(str(move.source), str(move.destination))
        done.append({"from": str(move.source), "to": str(move.destination)})
    (root / LOG_NAME).write_text(json.dumps(done, indent=2), encoding="utf-8")


def undo_moves(root: Path) -> tuple[int, list[str]]:
    """Reverse the last run. Returns (restored_count, names_that_were_skipped)."""
    log = root / LOG_NAME
    if not log.exists():
        return -1, []
    entries = json.loads(log.read_text(encoding="utf-8"))
    restored, skipped = 0, []
    for entry in reversed(entries):
        source, destination = Path(entry["from"]), Path(entry["to"])
        if not destination.exists() or source.exists():
            skipped.append(destination.name)
            continue
        shutil.move(str(destination), str(source))
        restored += 1
        try:
            destination.parent.rmdir()  # remove the category folder if now empty
        except OSError:
            pass
    log.unlink()
    return restored, skipped
