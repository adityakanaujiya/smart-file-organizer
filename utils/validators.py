"""Validation helpers."""

from __future__ import annotations

from pathlib import Path


def validate_directory(path: str | Path) -> tuple[bool, str]:
    """Validate a directory path provided by the user."""
    candidate = Path(path).expanduser() if path else Path()
    if not path:
        return False, "Please select a folder first."
    if not candidate.exists():
        return False, "The selected folder does not exist."
    if not candidate.is_dir():
        return False, "The selected path is not a folder."
    return True, ""


def validate_search_query(query: str) -> tuple[bool, str]:
    """Validate a search string."""
    if not query.strip():
        return False, "Enter a file name or extension to search."
    return True, ""

