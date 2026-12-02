import json
from pathlib import Path

import pytest

from todo_list.models import Task
from todo_list.storage import JsonTaskStorage, StorageError


def test_storage_round_trip(tmp_path: Path) -> None:
    storage = JsonTaskStorage(tmp_path / "nested" / "tasks.json")
    task = Task.create("123", "Write tests")
    task.mark_completed()
    storage.save([task])
    loaded = storage.load()
    assert loaded == [task]


def test_non_object_entry_is_reported_instead_of_dropped(tmp_path: Path) -> None:
    path = tmp_path / "tasks.json"
    path.write_text('["not a task object"]', encoding="utf-8")
    storage = JsonTaskStorage(path)
    with pytest.raises(StorageError, match="invalid task data"):
        storage.load()


def test_non_utf8_file_is_reported_as_storage_error(tmp_path: Path) -> None:
    path = tmp_path / "tasks.json"
    path.write_bytes(b"\xff\xfe\x00 not utf-8")
    storage = JsonTaskStorage(path)
    with pytest.raises(StorageError, match="Could not read task file"):
        storage.load()


def test_empty_file_loads_as_no_tasks(tmp_path: Path) -> None:
    path = tmp_path / "tasks.json"
    path.write_text("", encoding="utf-8")
    assert JsonTaskStorage(path).load() == []


def test_whitespace_only_file_loads_as_no_tasks(tmp_path: Path) -> None:
    path = tmp_path / "tasks.json"
    path.write_text("  \n", encoding="utf-8")
    assert JsonTaskStorage(path).load() == []


def test_duplicate_task_ids_are_rejected(tmp_path: Path) -> None:
    path = tmp_path / "tasks.json"
    task = Task.create("123", "Write tests")
    payload = [task.to_dict(), task.to_dict()]
    path.write_text(json.dumps(payload), encoding="utf-8")
    storage = JsonTaskStorage(path)
    with pytest.raises(StorageError, match="duplicate task IDs"):
        storage.load()


def test_missing_file_loads_as_no_tasks(tmp_path: Path) -> None:
    storage = JsonTaskStorage(tmp_path / "tasks.json")
    assert storage.load() == []


def test_non_array_file_is_rejected(tmp_path: Path) -> None:
    path = tmp_path / "tasks.json"
    path.write_text('{"tasks": []}', encoding="utf-8")
    storage = JsonTaskStorage(path)
    with pytest.raises(StorageError, match="must contain a JSON array"):
        storage.load()
