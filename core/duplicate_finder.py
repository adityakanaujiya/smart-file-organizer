"""Duplicate file detection using MD5 hashes."""

from __future__ import annotations

import hashlib
from pathlib import Path

from core.file_scanner import FileScanner


class DuplicateFinder:
    """Find and remove duplicate files."""

    def __init__(self, scanner: FileScanner | None = None) -> None:
        self.scanner = scanner or FileScanner()

    def find_duplicates(
        self,
        directory: Path,
        progress_callback=None,
        status_callback=None,
    ) -> dict[str, list[Path]]:
        """Return files grouped by identical content hash."""
        files = self.scanner.iter_files(directory)
        hashes: dict[str, list[Path]] = {}
        total = max(len(files), 1)

        for index, file_path in enumerate(files, start=1):
            try:
                file_hash = self._hash_file(file_path)
                hashes.setdefault(file_hash, []).append(file_path)
            except OSError:
                continue

            if status_callback:
                status_callback(f"Hashing {file_path.name}")
            if progress_callback:
                progress_callback(index / total)

        return {key: group for key, group in hashes.items() if len(group) > 1}

    def remove_duplicates(self, duplicates: dict[str, list[Path]]) -> tuple[int, int]:
        """Delete all but the first file in each duplicate group."""
        removed_count = 0
        bytes_recovered = 0

        for group in duplicates.values():
            for duplicate in group[1:]:
                try:
                    bytes_recovered += duplicate.stat().st_size
                    duplicate.unlink()
                    removed_count += 1
                except OSError:
                    continue
        return removed_count, bytes_recovered

    def _hash_file(self, file_path: Path, chunk_size: int = 8192) -> str:
        """Compute the MD5 hash of a file."""
        digest = hashlib.md5()
        with file_path.open("rb") as file:
            for chunk in iter(lambda: file.read(chunk_size), b""):
                digest.update(chunk)
        return digest.hexdigest()

