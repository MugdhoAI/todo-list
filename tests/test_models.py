import pytest

from todo_list.models import Task


def test_task_round_trip_through_dict() -> None:
    task = Task.create("abc", "Write tests")
    task.mark_completed()
    restored = Task.from_dict(task.to_dict())
    assert restored == task


def test_mark_completed_sets_timestamp_only_once() -> None:
    task = Task.create("abc", "Write tests")
    task.mark_completed()
    first_completed_at = task.completed_at
    task.mark_completed()
    assert task.completed_at == first_completed_at


def test_mark_pending_clears_completion() -> None:
    task = Task.create("abc", "Write tests")
    task.mark_completed()
    task.mark_pending()
    assert task.completed is False
    assert task.completed_at is None


def test_from_dict_rejects_missing_fields() -> None:
    with pytest.raises(ValueError, match="missing required fields"):
        Task.from_dict({"id": "abc", "title": "Write tests"})


def test_from_dict_rejects_empty_id() -> None:
    with pytest.raises(ValueError, match="id cannot be empty"):
        Task.from_dict(
            {
                "id": "   ",
                "title": "Write tests",
                "completed": False,
                "created_at": "2026-11-08T00:00:00+00:00",
            }
        )


def test_from_dict_rejects_empty_title() -> None:
    with pytest.raises(ValueError, match="title cannot be empty"):
        Task.from_dict(
            {
                "id": "abc",
                "title": "   ",
                "completed": False,
                "created_at": "2026-11-08T00:00:00+00:00",
            }
        )


def test_from_dict_rejects_over_limit_title() -> None:
    with pytest.raises(ValueError, match="cannot exceed 200 characters"):
        Task.from_dict(
            {
                "id": "abc",
                "title": "x" * 201,
                "completed": False,
                "created_at": "2026-11-08T00:00:00+00:00",
            }
        )


def test_from_dict_rejects_completed_task_without_timestamp() -> None:
    with pytest.raises(ValueError, match="must have a completed_at"):
        Task.from_dict(
            {
                "id": "abc",
                "title": "Write tests",
                "completed": True,
                "created_at": "2026-11-08T00:00:00+00:00",
                "completed_at": None,
            }
        )


def test_from_dict_rejects_pending_task_with_timestamp() -> None:
    with pytest.raises(ValueError, match="cannot have a completed_at"):
        Task.from_dict(
            {
                "id": "abc",
                "title": "Write tests",
                "completed": False,
                "created_at": "2026-11-08T00:00:00+00:00",
                "completed_at": "2026-11-08T01:00:00+00:00",
            }
        )


def test_from_dict_rejects_wrong_types() -> None:
    with pytest.raises(ValueError, match="must be strings"):
        Task.from_dict(
            {
                "id": "abc",
                "title": "Write tests",
                "completed": False,
                "created_at": 123,
            }
        )
    with pytest.raises(ValueError, match="must be a boolean"):
        Task.from_dict(
            {
                "id": "abc",
                "title": "Write tests",
                "completed": "no",
                "created_at": "2026-11-08T00:00:00+00:00",
            }
        )
    with pytest.raises(ValueError, match="must be a string or null"):
        Task.from_dict(
            {
                "id": "abc",
                "title": "Write tests",
                "completed": True,
                "created_at": "2026-11-08T00:00:00+00:00",
                "completed_at": 123,
            }
        )


def test_from_dict_strips_surrounding_whitespace_from_title() -> None:
    task = Task.from_dict(
        {
            "id": "abc",
            "title": "  Write tests  ",
            "completed": False,
            "created_at": "2026-11-08T00:00:00+00:00",
        }
    )
    assert task.title == "Write tests"


def test_from_dict_rejects_unparseable_created_at() -> None:
    with pytest.raises(ValueError, match="created_at must be a valid ISO 8601"):
        Task.from_dict(
            {
                "id": "abc",
                "title": "Write tests",
                "completed": False,
                "created_at": "not a timestamp",
            }
        )


def test_from_dict_rejects_unparseable_completed_at() -> None:
    with pytest.raises(ValueError, match="completed_at must be a valid ISO 8601"):
        Task.from_dict(
            {
                "id": "abc",
                "title": "Write tests",
                "completed": True,
                "created_at": "2026-11-08T00:00:00+00:00",
                "completed_at": "yesterday",
            }
        )


def test_create_strips_surrounding_whitespace_from_title() -> None:
    task = Task.create("abc", "  Write tests  ")
    assert task.title == "Write tests"


def test_create_rejects_empty_title() -> None:
    with pytest.raises(ValueError, match="title cannot be empty"):
        Task.create("abc", "   ")


def test_create_rejects_over_limit_title() -> None:
    with pytest.raises(ValueError, match="cannot exceed 200 characters"):
        Task.create("abc", "x" * 201)


def test_from_dict_accepts_title_of_exactly_200_characters() -> None:
    task = Task.from_dict(
        {
            "id": "abc",
            "title": "x" * 200,
            "completed": False,
            "created_at": "2026-11-08T00:00:00+00:00",
        }
    )
    assert len(task.title) == 200
