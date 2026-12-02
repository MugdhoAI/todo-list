from __future__ import annotations

import json
import os
from pathlib import Path
from tempfile import NamedTemporaryFile

from .models import Task


class StorageError(RuntimeError):
    """Raised when task data cannot be read or written safely."""


class JsonTaskStorage:
    def __init__(self, path: Path) -> None:
        self.path = path.expanduser()

    def load(self) -> list[Task]:
        if not self.path.exists():
            return []

        try:
            text = self.path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as exc:
            raise StorageError(f"Could not read task file: {self.path}") from exc

        if not text.strip():
            return []

        try:
            raw = json.loads(text)
        except json.JSONDecodeError as exc:
            raise StorageError(f"Could not read task file: {self.path}") from exc

        if not isinstance(raw, list):
            raise StorageError("Task file must contain a JSON array")

        try:
            tasks = []
            for item in raw:
                if not isinstance(item, dict):
                    raise ValueError("Task file contains a non-object entry")
                tasks.append(Task.from_dict(item))
        except ValueError as exc:
            raise StorageError("Task file contains invalid task data") from exc

        if len({task.id for task in tasks}) != len(tasks):
            raise StorageError("Task file contains duplicate task IDs")
        return tasks

    def save(self, tasks: list[Task]) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        payload = json.dumps(
            [task.to_dict() for task in tasks],
            indent=2,
            ensure_ascii=False,
        )

        try:
            with NamedTemporaryFile(
                "w",
                encoding="utf-8",
                dir=self.path.parent,
                prefix=f".{self.path.name}.",
                suffix=".tmp",
                delete=False,
            ) as temporary:
                temporary.write(payload)
                temporary.write("\n")
                temporary_path = Path(temporary.name)
            os.replace(temporary_path, self.path)
        except OSError as exc:
            if "temporary_path" in locals():
                temporary_path.unlink(missing_ok=True)
            raise StorageError(f"Could not write task file: {self.path}") from exc
