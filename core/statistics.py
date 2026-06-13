"""Dashboard statistics helpers."""

from __future__ import annotations

from pathlib import Path

from core.duplicate_finder import DuplicateFinder
from core.file_scanner import FileScanner


class StatisticsManager:
    """Compute dashboard statistics for the selected directory."""

    def __init__(
        self,
        scanner: FileScanner | None = None,
        duplicate_finder: DuplicateFinder | None = None,
    ) -> None:
        self.scanner = scanner or FileScanner()
        self.duplicate_finder = duplicate_finder or DuplicateFinder(self.scanner)

    def build_dashboard_stats(self, directory: Path) -> dict:
        """Aggregate a lightweight dashboard snapshot."""
        overview = self.scanner.collect_overview(directory)
        duplicates = self.duplicate_finder.find_duplicates(directory)
        duplicate_count = sum(max(len(group) - 1, 0) for group in duplicates.values())
        space_saved = 0
        for group in duplicates.values():
            for duplicate in group[1:]:
                try:
                    space_saved += duplicate.stat().st_size
                except OSError:
                    continue

        return {
            "total_files": overview["total_files"],
            "total_folders": overview["total_folders"],
            "categories": len(overview["category_counts"]),
            "category_counts": overview["category_counts"],
            "duplicates": duplicate_count,
            "storage_organized": overview["total_size"] - space_saved,
            "space_saved": space_saved,
        }

