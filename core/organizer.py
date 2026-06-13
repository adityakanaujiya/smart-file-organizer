"""Main file organization workflow."""

from __future__ import annotations

from datetime import datetime
from pathlib import Path

from core.category_manager import CategoryManager
from core.file_scanner import FileScanner
from core.undo_manager import UndoManager
from utils.constants import MONTH_NAMES
from utils.helpers import safe_move


class FileOrganizer:
    """Organize files into folders by category and optional date."""

    def __init__(
        self,
        category_manager: CategoryManager | None = None,
        scanner: FileScanner | None = None,
        undo_manager: UndoManager | None = None,
    ) -> None:
        self.category_manager = category_manager or CategoryManager()
        self.scanner = scanner or FileScanner(self.category_manager)
        self.undo_manager = undo_manager

    def organize(
        self,
        directory: Path,
        organize_by_date: bool = False,
        progress_callback=None,
        status_callback=None,
    ) -> dict:
        """Organize files in the selected directory and return a summary."""
        files = self.scanner.iter_files(directory, recursive=False)
        moved_files: list[dict[str, str]] = []
        skipped = 0
        total = max(len(files), 1)

        for index, file_path in enumerate(files, start=1):
            try:
                category = self.category_manager.get_category(file_path)
                destination = directory / category

                if organize_by_date:
                    modified = datetime.fromtimestamp(file_path.stat().st_mtime)
                    destination = (
                        destination
                        / str(modified.year)
                        / MONTH_NAMES[modified.month - 1]
                    )

                moved_to = safe_move(file_path, destination / file_path.name)
                moved_files.append(
                    {"source": str(file_path), "destination": str(moved_to)}
                )
                if status_callback:
                    status_callback(f"Moved {file_path.name} -> {moved_to.parent.name}")
            except OSError:
                skipped += 1

            if progress_callback:
                progress_callback(index / total)

        if self.undo_manager and moved_files:
            self.undo_manager.record_operation(moved_files)

        return {"moved": len(moved_files), "skipped": skipped, "moves": moved_files}

