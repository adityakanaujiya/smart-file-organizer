"""Undo history management."""

from __future__ import annotations

from pathlib import Path

from utils.helpers import load_json, save_json, safe_move, timestamp_now


class UndoManager:
    """Persist and restore file move batches."""

    def __init__(self, history_path: Path) -> None:
        self.history_path = history_path

    def record_operation(self, moves: list[dict[str, str]]) -> None:
        """Append a move batch to undo history."""
        history = load_json(self.history_path, [])
        history.append({"timestamp": timestamp_now(), "moves": moves})
        save_json(self.history_path, history)

    def undo_last_operation(self) -> tuple[int, list[str]]:
        """Restore the most recent organization batch."""
        history = load_json(self.history_path, [])
        if not history:
            return 0, []

        batch = history.pop()
        restored = 0
        errors: list[str] = []

        for move in reversed(batch.get("moves", [])):
            source = Path(move["destination"])
            destination = Path(move["source"])
            try:
                if source.exists():
                    safe_move(source, destination)
                    restored += 1
            except OSError as exc:
                errors.append(f"{source.name}: {exc}")

        save_json(self.history_path, history)
        return restored, errors

    def get_recent_operations(self, limit: int = 5) -> list[dict]:
        """Return recent move batches for the activity feed."""
        history = load_json(self.history_path, [])
        return list(reversed(history[-limit:]))

