"""Extension-to-category mapping logic."""

from __future__ import annotations

from pathlib import Path

from utils.constants import CATEGORY_MAP


class CategoryManager:
    """Resolve file categories based on known extensions."""

    def get_category(self, file_path: Path) -> str:
        """Return the category name for a file path."""
        extension = file_path.suffix.lower()
        for category, extensions in CATEGORY_MAP.items():
            if extension in extensions:
                return category
        return "Others"

