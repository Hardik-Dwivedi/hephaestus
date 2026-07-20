from __future__ import annotations

import json
from pathlib import Path

from statestore.base import StateStore


class FileStateStore(StateStore):
    """
    Persists workspace snapshots as JSON files.

    Default layout:

    /workspace/
        state/
            workspace_snapshot.json
    """

    def __init__(
        self,
        root: str | Path = "/workspace/state",
        filename: str = "workspace_snapshot.json",
    ):
        self._root = Path(root)
        self._path = self._root / filename

    def exists(self) -> bool:
        return self._path.exists()

    def load(self) -> dict:
        if not self.exists():
            raise FileNotFoundError(
                f"No workspace snapshot found at '{self._path}'."
            )

        with self._path.open("r", encoding="utf-8") as f:
            return json.load(f)

    def save(self, snapshot: dict) -> None:
        self._root.mkdir(parents=True, exist_ok=True)

        # Atomic write
        temp_path = self._path.with_suffix(".tmp")

        with temp_path.open("w", encoding="utf-8") as f:
            json.dump(snapshot, f, indent=2)

        temp_path.replace(self._path)

    def delete(self) -> None:
        if self.exists():
            self._path.unlink()

    @property
    def path(self) -> Path:
        return self._path