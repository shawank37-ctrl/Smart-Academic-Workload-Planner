import pytest

from services.dependency_service import (
    create_task_dependency,
    list_task_dependencies,
)
from services.task_service import change_task_status


def test_dependency_is_created(user_id, add_task):
    task_a = add_task(3, title="Assignment")
    task_b = add_task(2, title="Presentation")

    create_task_dependency(user_id, task_a, task_b)

    dependencies = list_task_dependencies(user_id)

    assert len(dependencies) == 1
    assert dependencies[0]["prerequisite_task_id"] == task_a
    assert dependencies[0]["dependent_task_id"] == task_b


def test_circular_dependency_is_rejected(user_id, add_task):
    task_a = add_task(2, title="Task A")
    task_b = add_task(2, title="Task B")
    task_c = add_task(2, title="Task C")

    create_task_dependency(user_id, task_a, task_b)
    create_task_dependency(user_id, task_b, task_c)

    with pytest.raises(ValueError, match="Circular dependency"):
        create_task_dependency(user_id, task_c, task_a)


def test_self_dependency_is_rejected(user_id, add_task):
    task_a = add_task(2, title="Task A")

    with pytest.raises(ValueError, match="cannot depend on itself"):
        create_task_dependency(user_id, task_a, task_a)


def test_incomplete_prerequisite_blocks_completion(user_id, add_task):
    task_a = add_task(3, title="Assignment")
    task_b = add_task(2, title="Presentation")

    create_task_dependency(user_id, task_a, task_b)

    with pytest.raises(ValueError, match="Complete these prerequisite tasks"):
        change_task_status(user_id, task_b, "completed")


def test_completed_prerequisite_allows_completion(user_id, add_task):
    task_a = add_task(3, title="Assignment")
    task_b = add_task(2, title="Presentation")

    create_task_dependency(user_id, task_a, task_b)

    change_task_status(user_id, task_a, "completed")
    change_task_status(user_id, task_b, "completed")

    from repositories.task_repository import get_tasks

    tasks = {task["task_id"]: task for task in get_tasks(user_id)}

    assert tasks[task_a]["status"] == "completed"
    assert tasks[task_b]["status"] == "completed"
