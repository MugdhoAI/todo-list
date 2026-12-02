from __future__ import annotations

from uuid import uuid4

from .models import Task
from .storage import JsonTaskStorage


class TaskNotFoundError(LookupError):
    """Raised when a requested task does not exist."""


class AmbiguousTaskIdError(ValueError):
    """Raised when a task ID prefix matches more than one task."""


class TaskService:
    def __init__(self, storage: JsonTaskStorage) -> None:
        self.storage = storage

    def list_tasks(self, status: str = "all") -> list[Task]:
        tasks = self.storage.load()
        if status == "pending":
            return [task for task in tasks if not task.completed]
        if status == "completed":
            return [task for task in tasks if task.completed]
        if status == "all":
            return tasks
        raise ValueError("Status must be one of: all, pending, completed")

    def search_tasks(self, query: str) -> list[Task]:
        normalized_query = query.strip().casefold()
        if not normalized_query:
            raise ValueError("Search query cannot be empty")
        return [
            task
            for task in self.storage.load()
            if normalized_query in task.title.casefold()
        ]

    def add_task(self, title: str) -> Task:
        normalized_title = self._normalize_title(title)

        tasks = self.storage.load()
        task = Task.create(str(uuid4()), normalized_title)
        tasks.append(task)
        self.storage.save(tasks)
        return task

    def edit_task(self, task_id: str, title: str) -> Task:
        normalized_title = self._normalize_title(title)
        tasks = self.storage.load()
        task = self._find(tasks, task_id)
        task.title = normalized_title
        self.storage.save(tasks)
        return task

    @staticmethod
    def _normalize_title(title: str) -> str:
        normalized_title = title.strip()
        if not normalized_title:
            raise ValueError("Task title cannot be empty")
        if len(normalized_title) > 200:
            raise ValueError("Task title cannot exceed 200 characters")
        return normalized_title

    def complete_task(self, task_id: str) -> Task:
        tasks = self.storage.load()
        task = self._find(tasks, task_id)
        task.mark_completed()
        self.storage.save(tasks)
        return task

    def reopen_task(self, task_id: str) -> Task:
        tasks = self.storage.load()
        task = self._find(tasks, task_id)
        task.mark_pending()
        self.storage.save(tasks)
        return task

    def delete_task(self, task_id: str) -> Task:
        tasks = self.storage.load()
        task = self._find(tasks, task_id)
        tasks.remove(task)
        self.storage.save(tasks)
        return task

    def clear_completed(self) -> int:
        tasks = self.storage.load()
        remaining = [task for task in tasks if not task.completed]
        removed = len(tasks) - len(remaining)
        if removed:
            self.storage.save(remaining)
        return removed

    def stats(self) -> dict[str, int]:
        tasks = self.storage.load()
        completed = sum(1 for task in tasks if task.completed)
        return {
            "total": len(tasks),
            "pending": len(tasks) - completed,
            "completed": completed,
        }

    @staticmethod
    def _find(tasks: list[Task], task_id: str) -> Task:
        normalized_id = task_id.strip()
        if not normalized_id:
            raise TaskNotFoundError("Task ID cannot be empty")
        for task in tasks:
            if task.id == normalized_id:
                return task
        folded_id = normalized_id.casefold()
        matches = [
            task for task in tasks if task.id.casefold().startswith(folded_id)
        ]
        if len(matches) == 1:
            return matches[0]
        if len(matches) > 1:
            matched_ids = ", ".join(task.id for task in matches)
            raise AmbiguousTaskIdError(
                f"Task ID prefix matches {len(matches)} tasks: "
                f"{normalized_id} ({matched_ids})"
            )
        raise TaskNotFoundError(f"Task not found: {normalized_id}")
