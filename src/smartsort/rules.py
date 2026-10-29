"""Rule-based classification: map a file extension to a category folder."""

from __future__ import annotations

from pathlib import Path

CATEGORIES: dict[str, set[str]] = {
    "Images": {".jpg", ".jpeg", ".png", ".gif", ".webp", ".bmp", ".svg", ".heic"},
    "Documents": {".pdf", ".doc", ".docx", ".txt", ".md", ".rtf", ".odt", ".pptx", ".ppt"},
    "Spreadsheets": {".xls", ".xlsx", ".csv", ".ods"},
    "Code": {".py", ".js", ".ts", ".java", ".c", ".cpp", ".cs", ".html", ".css", ".json", ".ipynb"},
    "Archives": {".zip", ".rar", ".7z", ".tar", ".gz"},
    "Audio": {".mp3", ".wav", ".flac", ".m4a", ".ogg"},
    "Video": {".mp4", ".mkv", ".mov", ".avi", ".webm"},
    "Installers": {".exe", ".msi", ".dmg", ".apk"},
}

# Folder used when neither the rules nor the AI can decide.
FALLBACK = "Other"


def classify_by_extension(path: Path) -> str | None:
    """Return the category for a file based on its extension, or None if unknown."""
    ext = path.suffix.lower()
    for category, extensions in CATEGORIES.items():
        if ext in extensions:
            return category
    return None
