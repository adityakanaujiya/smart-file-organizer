"""Helper utilities shared across modules."""

from __future__ import annotations

import json
import shutil
import sys
from datetime import datetime
from pathlib import Path
from typing import Any

from utils.constants import DATE_FORMAT, DEFAULT_SETTINGS


def ensure_directory(path: Path) -> None:
    """Create a directory if it does not already exist."""
    path.mkdir(parents=True, exist_ok=True)


def load_json(path: Path, fallback: Any) -> Any:
    """Load JSON data from disk with a fallback value."""
    try:
        if path.exists():
            with path.open("r", encoding="utf-8") as file:
                return json.load(file)
    except (json.JSONDecodeError, OSError):
        pass
    return fallback


def save_json(path: Path, data: Any) -> None:
    """Persist JSON data to disk."""
    ensure_directory(path.parent)
    with path.open("w", encoding="utf-8") as file:
        json.dump(data, file, indent=4)


def timestamp_now() -> str:
    """Return the current timestamp formatted for storage."""
    return datetime.now().strftime(DATE_FORMAT)


def unique_destination_path(destination: Path) -> Path:
    """Generate a unique destination path if a file already exists."""
    if not destination.exists():
        return destination

    stem = destination.stem
    suffix = destination.suffix
    counter = 1
    while True:
        candidate = destination.with_name(f"{stem}_{counter}{suffix}")
        if not candidate.exists():
            return candidate
        counter += 1


def safe_move(source: Path, destination: Path) -> Path:
    """Move a file while preventing accidental overwrites."""
    ensure_directory(destination.parent)
    final_destination = unique_destination_path(destination)
    shutil.move(str(source), str(final_destination))
    return final_destination


def format_bytes(size: int | float) -> str:
    """Convert a byte count into a readable string."""
    units = ["B", "KB", "MB", "GB", "TB"]
    value = float(size)
    for unit in units:
        if value < 1024 or unit == units[-1]:
            return f"{value:.2f} {unit}"
        value /= 1024
    return f"{size} B"


def bootstrap_project(project_root: Path) -> None:
    """Create folders and default data files required by the app."""
    required_directories = [
        project_root / "assets" / "icons",
        project_root / "assets" / "images",
        project_root / "assets" / "themes",
        project_root / "logs",
        project_root / "data",
    ]
    for directory in required_directories:
        ensure_directory(directory)

    settings_path = project_root / "data" / "settings.json"
    undo_path = project_root / "data" / "undo_history.json"

    if not settings_path.exists():
        save_json(settings_path, DEFAULT_SETTINGS)
    if not undo_path.exists():
        save_json(undo_path, [])

    ensure_tk_runtime_assets(project_root)


def ensure_tk_runtime_assets(project_root: Path) -> None:
    """Copy Tcl/Tk script folders into the project when available.

    Some Windows Python installs ship Tk, but fail to resolve the runtime
    script directories reliably. Keeping a local copy gives the app a stable
    fallback that can be pointed to explicitly during startup.
    """
    python_root = Path(sys.base_prefix)
    source_root = python_root / "tcl"
    theme_root = project_root / "assets" / "themes"

    for folder_name in ("tcl8.6", "tk8.6"):
        source = source_root / folder_name
        destination = theme_root / folder_name
        if source.exists() and not destination.exists():
            shutil.copytree(source, destination)
