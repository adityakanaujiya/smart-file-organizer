"""Directory scanning and search utilities."""

from __future__ import annotations

from pathlib import Path

from core.category_manager import CategoryManager
from utils.constants import PROJECT_DIRNAME, SKIP_DIRECTORIES


class FileScanner:
    """Scan directories for files, counts, and search results."""

    def __init__(self, category_manager: CategoryManager | None = None) -> None:
        self.category_manager = category_manager or CategoryManager()

    def iter_files(self, directory: Path, recursive: bool = True) -> list[Path]:
        """Return file paths contained in a directory."""
        return self.iter_items(directory, recursive=recursive, include_dirs=False)

    def iter_items(
        self,
        directory: Path,
        recursive: bool = True,
        include_files: bool = True,
        include_dirs: bool = True,
    ) -> list[Path]:
        """Return files and/or folders from a directory."""
        iterator = directory.rglob("*") if recursive else directory.glob("*")
        items: list[Path] = []
        for path in iterator:
            if self._is_ignored(path):
                continue
            if path.is_file() and include_files:
                items.append(path)
            elif path.is_dir() and include_dirs:
                items.append(path)
        return items

    def search_files(self, directory: Path, query: str) -> list[Path]:
        """Search files by partial name or extension."""
        results = self.search_items(
            directory,
            query=query,
            target="files",
        )
        return [item for item in results if item.is_file()]

    def search_items(
        self,
        directory: Path,
        query: str = "",
        target: str = "all",
        extension: str = "",
        category: str = "All",
        recursive: bool = True,
    ) -> list[Path]:
        """Search files and folders using simple filters."""
        query_lower = query.strip().lower()
        normalized_extension = extension.strip().lower()
        if normalized_extension and not normalized_extension.startswith("."):
            normalized_extension = f".{normalized_extension}"

        include_files = target in {"all", "files"}
        include_dirs = target in {"all", "folders"}
        results: list[Path] = []

        for item in self.iter_items(
            directory,
            recursive=recursive,
            include_files=include_files,
            include_dirs=include_dirs,
        ):
            name = item.name.lower()
            if query_lower and query_lower not in name and item.suffix.lower() != query_lower:
                continue

            if item.is_file():
                if normalized_extension and item.suffix.lower() != normalized_extension:
                    continue
                if category != "All" and self.category_manager.get_category(item) != category:
                    continue
            elif normalized_extension or category != "All":
                continue

            results.append(item)

        return sorted(results, key=lambda path: (path.is_file(), str(path).lower()))

    def collect_overview(self, directory: Path) -> dict:
        """Collect file and folder counts for dashboard display."""
        files = self.iter_files(directory)
        folders = [
            path
            for path in directory.rglob("*")
            if path.is_dir() and path.name not in SKIP_DIRECTORIES
        ]
        category_counts: dict[str, int] = {}
        total_size = 0

        for file_path in files:
            category = self.category_manager.get_category(file_path)
            category_counts[category] = category_counts.get(category, 0) + 1
            try:
                total_size += file_path.stat().st_size
            except OSError:
                continue

        return {
            "total_files": len(files),
            "total_folders": len(folders),
            "category_counts": category_counts,
            "total_size": total_size,
        }

    def _is_ignored(self, path: Path) -> bool:
        """Prevent the app from scanning its own internal project folders."""
        parts = {part.lower() for part in path.parts}
        return PROJECT_DIRNAME.lower() in parts and any(
            ignored in parts for ignored in SKIP_DIRECTORIES
        )
