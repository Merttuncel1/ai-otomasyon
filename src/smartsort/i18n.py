"""Tiny translation layer: every user-facing message exists in English and Turkish."""

from __future__ import annotations

import os

SUPPORTED = ("en", "tr")
DEFAULT = "en"

MESSAGES: dict[str, dict[str, str]] = {
    "en": {
        "plan_header": "Plan for {folder} ({count} file(s)):",
        "move_line": "  {name}  ->  {category}/",
        "nothing_to_do": "Nothing to organize in {folder}.",
        "dry_run_hint": "Dry run only. Nothing was moved. Re-run with --apply to move the files.",
        "applied": "Done. Moved {count} file(s). Undo anytime with: smartsort undo {folder}",
        "undo_done": "Restored {count} file(s) to their original place.",
        "undo_nothing": "No SmartSort log found in {folder}. Nothing to undo.",
        "undo_skipped": "  Skipped {name}: it is no longer where SmartSort put it.",
        "ai_disabled": "AI mode is off or unavailable (set ANTHROPIC_API_KEY and install the 'ai' extra). Using rules only.",
        "not_a_folder": "Error: {folder} is not a folder.",
    },
    "tr": {
        "plan_header": "{folder} için plan ({count} dosya):",
        "move_line": "  {name}  ->  {category}/",
        "nothing_to_do": "{folder} içinde düzenlenecek bir şey yok.",
        "dry_run_hint": "Sadece deneme çalıştırması. Hiçbir şey taşınmadı. Dosyaları taşımak için --apply ile tekrar çalıştır.",
        "applied": "Bitti. {count} dosya taşındı. İstediğin zaman geri al: smartsort undo {folder}",
        "undo_done": "{count} dosya eski yerine geri getirildi.",
        "undo_nothing": "{folder} içinde SmartSort kaydı bulunamadı. Geri alınacak bir şey yok.",
        "undo_skipped": "  {name} atlandı: artık SmartSort'un koyduğu yerde değil.",
        "ai_disabled": "Yapay zeka modu kapalı ya da kullanılamıyor (ANTHROPIC_API_KEY ayarla ve 'ai' ekini kur). Sadece kurallar kullanılıyor.",
        "not_a_folder": "Hata: {folder} bir klasör değil.",
    },
}


def resolve_lang(requested: str | None = None) -> str:
    """Pick a language: explicit flag, then SMARTSORT_LANG env var, then English."""
    for candidate in (requested, os.environ.get("SMARTSORT_LANG")):
        if candidate and candidate.lower() in SUPPORTED:
            return candidate.lower()
    return DEFAULT


def t(key: str, lang: str = DEFAULT, **kwargs: object) -> str:
    """Translate a message key, falling back to English if the key is missing."""
    table = MESSAGES.get(lang, MESSAGES[DEFAULT])
    template = table.get(key) or MESSAGES[DEFAULT][key]
    return template.format(**kwargs)
