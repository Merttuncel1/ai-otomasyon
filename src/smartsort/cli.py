"""Command line entry point: `smartsort organize <folder>` and `smartsort undo <folder>`."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from . import __version__
from .ai import make_ai_classifier
from .i18n import SUPPORTED, resolve_lang, t
from .organizer import apply_moves, plan_moves, undo_moves


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="smartsort",
        description="Tidy a messy folder. / Dağınık bir klasörü düzenle.",
    )
    parser.add_argument("--version", action="version", version=f"smartsort {__version__}")
    parser.add_argument("--lang", choices=SUPPORTED, help="Language / Dil (en, tr)")
    sub = parser.add_subparsers(dest="command", required=True)

    organize = sub.add_parser("organize", help="Sort files into category folders")
    organize.add_argument("folder", type=Path)
    organize.add_argument("--apply", action="store_true", help="Actually move the files")
    organize.add_argument("--ai", action="store_true", help="Ask Claude about unclear files")

    undo = sub.add_parser("undo", help="Undo the last organize run")
    undo.add_argument("folder", type=Path)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    lang = resolve_lang(args.lang)
    folder: Path = args.folder

    if not folder.is_dir():
        print(t("not_a_folder", lang, folder=folder), file=sys.stderr)
        return 1

    if args.command == "undo":
        restored, skipped = undo_moves(folder)
        if restored < 0:
            print(t("undo_nothing", lang, folder=folder))
            return 1
        for name in skipped:
            print(t("undo_skipped", lang, name=name))
        print(t("undo_done", lang, count=restored))
        return 0

    classifier = None
    if args.ai:
        classifier = make_ai_classifier()
        if classifier is None:
            print(t("ai_disabled", lang))

    moves = plan_moves(folder, classifier)
    if not moves:
        print(t("nothing_to_do", lang, folder=folder))
        return 0

    print(t("plan_header", lang, folder=folder, count=len(moves)))
    for move in moves:
        print(t("move_line", lang, name=move.source.name, category=move.category))

    if not args.apply:
        print(t("dry_run_hint", lang))
        return 0

    apply_moves(folder, moves)
    print(t("applied", lang, count=len(moves), folder=folder))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
