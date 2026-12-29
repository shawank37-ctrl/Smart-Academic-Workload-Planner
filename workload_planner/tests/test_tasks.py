import pytest
from database.db import get_connection
from repositories.task_repository import create_task
from services.task_service import list_tasks, change_task_status, remove_task, add_task, edit_task


@pytest.fixture
def other_user_task(test_database):
    connection = get_connection()
    try:
        cursor = connection.execute(
            "INSERT INTO users (username, password_hash) VALUES (?, ?)",
            ("other_student", "test_hash")
        )
        other_user_id = cursor.lastrowid

        cursor = connection.execute(
            """INSERT INTO courses (user_id, course_name, course_code)
               VALUES (?, ?, ?)""",
            (other_user_id, "Other Course", "OTHER101")
        )
        other_course_id = cursor.lastrowid
        connection.commit()
    finally:
        connection.close()

    task_id = create_task(
        other_user_id, other_course_id, "Other User Task",
        "", "Assignment", "2026-12-20", 3, 2
    )

    return {
        "user_id": other_user_id,
        "course_id": other_course_id,
        "task_id": task_id
    }


def test_user_cannot_list_other_users_tasks(user_id, other_user_task):
    tasks = list_tasks(user_id)

    assert all(
        task["task_id"] != other_user_task["task_id"]
        for task in tasks
    )


def test_user_cannot_update_other_users_task(user_id, other_user_task):
    with pytest.raises(ValueError, match="Task not found"):
        change_task_status(
            user_id, other_user_task["task_id"], "completed"
        )


def test_user_cannot_delete_other_users_task(user_id, other_user_task):
    with pytest.raises(ValueError, match="Task not found"):
        remove_task(user_id, other_user_task["task_id"])


def test_user_cannot_create_task_in_other_users_course(
    user_id, other_user_task
):
    with pytest.raises(Exception):
        add_task(
            user_id,
            other_user_task["course_id"],
            "Unauthorized Task",
            "",
            "Assignment",
            "2026-12-20",
            3,
            2
        )


def test_task_details_can_be_updated(user_id, course_id):
    task_id = add_task(
        user_id, course_id, "Old Quiz", "old", "Quiz",
        "2026-12-28", 2, 2
    )
    edit_task(
        user_id, task_id, course_id, "Updated Quiz", "updated details",
        "Assignment", "2026-12-30", 4, 3
    )
    task = next(task for task in list_tasks(user_id) if task["task_id"] == task_id)
    assert task["title"] == "Updated Quiz"
    assert task["description"] == "updated details"
    assert task["importance"] == 4
    assert task["estimated_effort"] == 3


def test_user_cannot_edit_other_users_task_details(user_id, other_user_task, course_id):
    with pytest.raises(ValueError, match="Task not found"):
        edit_task(
            user_id, other_user_task["task_id"], course_id, "Tampered", "",
            "Assignment", "2026-12-30", 3, 2
        )
