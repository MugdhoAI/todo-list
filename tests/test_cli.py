from argparse import Namespace
from pathlib import Path

from todo_list.cli import build_parser, run
from todo_list.service import TaskService
from todo_list.storage import JsonTaskStorage


def make_service(tmp_path: Path) -> TaskService:
    return TaskService(JsonTaskStorage(tmp_path / "tasks.json"))


def test_parser_accepts_search_command() -> None:
    args = build_parser().parse_args(["search", "python"])
    assert args.command == "search"
    assert args.query == "python"


def test_add_and_list_commands(capsys, tmp_path: Path) -> None:
    service = make_service(tmp_path)

    assert run(Namespace(command="add", title="  Write tests  "), service) == 0
    output = capsys.readouterr().out
    assert "Added: Write tests" in output

    assert run(Namespace(command="list", status="all"), service) == 0
    output = capsys.readouterr().out
    assert "Write tests" in output


def test_search_command_prints_matching_tasks(capsys, tmp_path: Path) -> None:
    service = make_service(tmp_path)
    service.add_task("Build Python CLI")
    service.add_task("Buy groceries")

    assert run(Namespace(command="search", query="PYTHON"), service) == 0
    output = capsys.readouterr().out
    assert "Build Python CLI" in output
    assert "Buy groceries" not in output


def test_done_and_delete_commands(capsys, tmp_path: Path) -> None:
    service = make_service(tmp_path)
    task = service.add_task("Temporary task")

    assert run(Namespace(command="done", task_id=task.id), service) == 0
    assert "Completed: Temporary task" in capsys.readouterr().out

    assert run(Namespace(command="delete", task_id=task.id), service) == 0
    assert "Deleted: Temporary task" in capsys.readouterr().out
    assert service.list_tasks() == []


def test_list_empty_collection_has_friendly_output(capsys, tmp_path: Path) -> None:
    service = make_service(tmp_path)

    assert run(Namespace(command="list", status="all"), service) == 0
    assert capsys.readouterr().out.strip() == "No tasks found."


def test_reopen_command(capsys, tmp_path: Path) -> None:
    service = make_service(tmp_path)
    task = service.add_task("Reopen me")
    service.complete_task(task.id)

    assert run(Namespace(command="reopen", task_id=task.id), service) == 0
    assert "Reopened: Reopen me" in capsys.readouterr().out
    assert service.list_tasks("pending") == [task]
    assert service.list_tasks("completed") == []


def test_edit_command(capsys, tmp_path: Path) -> None:
    service = make_service(tmp_path)
    task = service.add_task("Old title")

    assert (
        run(Namespace(command="edit", task_id=task.id, title="New title"), service)
        == 0
    )
    assert "Updated: New title" in capsys.readouterr().out
    assert service.list_tasks()[0].title == "New title"


def test_clear_command_wording_for_zero_one_and_many(capsys, tmp_path: Path) -> None:
    service = make_service(tmp_path)

    assert run(Namespace(command="clear"), service) == 0
    assert capsys.readouterr().out.strip() == "Cleared 0 completed tasks."

    first = service.add_task("Done one")
    service.complete_task(first.id)
    assert run(Namespace(command="clear"), service) == 0
    assert capsys.readouterr().out.strip() == "Cleared 1 completed task."

    second = service.add_task("Done two")
    third = service.add_task("Done three")
    service.complete_task(second.id)
    service.complete_task(third.id)
    assert run(Namespace(command="clear"), service) == 0
    assert capsys.readouterr().out.strip() == "Cleared 2 completed tasks."
    assert service.list_tasks() == []


def test_stats_command_prints_counts_by_status(capsys, tmp_path: Path) -> None:
    service = make_service(tmp_path)
    done = service.add_task("Done one")
    service.add_task("Still open")
    service.complete_task(done.id)

    assert run(Namespace(command="stats"), service) == 0
    output = capsys.readouterr().out
    assert "Total: 2" in output
    assert "Pending: 1" in output
    assert "Completed: 1" in output


def test_list_command_filters_by_status(capsys, tmp_path: Path) -> None:
    service = make_service(tmp_path)
    done = service.add_task("Done one")
    service.add_task("Still open")
    service.complete_task(done.id)

    assert run(Namespace(command="list", status="pending"), service) == 0
    output = capsys.readouterr().out
    assert "Still open" in output
    assert "Done one" not in output

    assert run(Namespace(command="list", status="completed"), service) == 0
    output = capsys.readouterr().out
    assert "Done one" in output
    assert "Still open" not in output
