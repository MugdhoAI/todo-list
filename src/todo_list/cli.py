from __future__ import annotations

import argparse
import os
from pathlib import Path

from . import __version__
from .models import Task
from .service import TaskNotFoundError, TaskService
from .storage import JsonTaskStorage, StorageError


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="todo",
        description="Manage a persistent command-line to-do list.",
    )
    parser.add_argument(
        "--version",
        action="version",
        version=f"%(prog)s {__version__}",
        help="Show the installed version and exit",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    add_parser = subparsers.add_parser("add", help="Add a new task")
    add_parser.add_argument("title", help="Task title")

    list_parser = subparsers.add_parser("list", help="List tasks")
    list_parser.add_argument(
        "--status",
        choices=("all", "pending", "completed"),
        default="all",
        help="Filter tasks by status (default: all)",
    )

    search_parser = subparsers.add_parser("search", help="Search tasks by title")
    search_parser.add_argument("query", help="Text to search for")

    complete_parser = subparsers.add_parser("done", help="Mark a task as completed")
    complete_parser.add_argument("task_id", help="Task ID")

    reopen_parser = subparsers.add_parser("reopen", help="Mark a task as pending again")
    reopen_parser.add_argument("task_id", help="Task ID")

    delete_parser = subparsers.add_parser("delete", help="Delete a task")
    delete_parser.add_argument("task_id", help="Task ID")

    edit_parser = subparsers.add_parser("edit", help="Change a task title")
    edit_parser.add_argument("task_id", help="Task ID")
    edit_parser.add_argument("title", help="New task title")

    subparsers.add_parser("clear", help="Delete all completed tasks")

    subparsers.add_parser("stats", help="Show task counts by status")

    return parser


def data_path() -> Path:
    configured = os.getenv("TODO_LIST_DATA_FILE")
    if configured:
        return Path(configured).expanduser()
    return Path.home() / ".todo-list" / "tasks.json"


def format_task(task: Task) -> str:
    marker = "x" if task.completed else " "
    return f"[{marker}] {task.id}  {task.title}"


def run(args: argparse.Namespace, service: TaskService) -> int:
    if args.command == "add":
        task = service.add_task(args.title)
        print(f"Added: {task.title}")
        print(f"ID: {task.id}")
        return 0

    if args.command == "list":
        tasks = service.list_tasks(args.status)
        if not tasks:
            print("No tasks found.")
            return 0
        for task in tasks:
            print(format_task(task))
        return 0

    if args.command == "search":
        tasks = service.search_tasks(args.query)
        if not tasks:
            print("No tasks found.")
            return 0
        for task in tasks:
            print(format_task(task))
        return 0

    if args.command == "done":
        task = service.complete_task(args.task_id)
        print(f"Completed: {task.title}")
        return 0

    if args.command == "reopen":
        task = service.reopen_task(args.task_id)
        print(f"Reopened: {task.title}")
        return 0

    if args.command == "delete":
        task = service.delete_task(args.task_id)
        print(f"Deleted: {task.title}")
        return 0

    if args.command == "edit":
        task = service.edit_task(args.task_id, args.title)
        print(f"Updated: {task.title}")
        return 0

    if args.command == "clear":
        removed = service.clear_completed()
        label = "task" if removed == 1 else "tasks"
        print(f"Cleared {removed} completed {label}.")
        return 0

    if args.command == "stats":
        counts = service.stats()
        print(f"Total: {counts['total']}")
        print(f"Pending: {counts['pending']}")
        print(f"Completed: {counts['completed']}")
        return 0

    raise ValueError(f"Unsupported command: {args.command}")


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    service = TaskService(JsonTaskStorage(data_path()))

    try:
        return run(args, service)
    except (TaskNotFoundError, StorageError, ValueError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    raise SystemExit(main())
