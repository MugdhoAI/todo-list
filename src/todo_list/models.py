from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone


def _require_iso_timestamp(value: str, field: str) -> None:
    try:
        datetime.fromisoformat(value)
    except ValueError:
        raise ValueError(
            f"Task {field} must be a valid ISO 8601 timestamp"
        ) from None


@dataclass(slots=True)
class Task:
    id: str
    title: str
    completed: bool = False
    created_at: str = ""
    completed_at: str | None = None

    @classmethod
    def create(cls, task_id: str, title: str) -> "Task":
        normalized_title = title.strip()
        if not normalized_title:
            raise ValueError("Task title cannot be empty")
        if len(normalized_title) > 200:
            raise ValueError("Task title cannot exceed 200 characters")
        return cls(
            id=task_id,
            title=normalized_title,
            created_at=datetime.now(timezone.utc).isoformat(),
        )

    def mark_completed(self) -> None:
        if not self.completed:
            self.completed = True
            self.completed_at = datetime.now(timezone.utc).isoformat()

    def mark_pending(self) -> None:
        if self.completed:
            self.completed = False
            self.completed_at = None

    def to_dict(self) -> dict[str, object]:
        return {
            "id": self.id,
            "title": self.title,
            "completed": self.completed,
            "created_at": self.created_at,
            "completed_at": self.completed_at,
        }

    @classmethod
    def from_dict(cls, data: dict[str, object]) -> "Task":
        required = ("id", "title", "completed", "created_at")
        if any(key not in data for key in required):
            raise ValueError("Task data is missing required fields")

        task_id = data["id"]
        title = data["title"]
        completed = data["completed"]
        created_at = data["created_at"]
        completed_at = data.get("completed_at")

        if not all(isinstance(value, str) for value in (task_id, title, created_at)):
            raise ValueError("Task id, title, and created_at must be strings")
        if not isinstance(completed, bool):
            raise ValueError("Task completed must be a boolean")
        if completed_at is not None and not isinstance(completed_at, str):
            raise ValueError("Task completed_at must be a string or null")
        if not task_id.strip():
            raise ValueError("Task id cannot be empty")
        normalized_title = title.strip()
        if not normalized_title:
            raise ValueError("Task title cannot be empty")
        if len(normalized_title) > 200:
            raise ValueError("Task title cannot exceed 200 characters")
        if completed and not completed_at:
            raise ValueError("Completed task must have a completed_at timestamp")
        if not completed and completed_at is not None:
            raise ValueError("Pending task cannot have a completed_at timestamp")
        _require_iso_timestamp(created_at, "created_at")
        if completed_at is not None:
            _require_iso_timestamp(completed_at, "completed_at")

        return cls(
            id=task_id,
            title=normalized_title,
            completed=completed,
            created_at=created_at,
            completed_at=completed_at,
        )
