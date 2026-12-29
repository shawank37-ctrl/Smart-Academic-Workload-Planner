from datetime import date, timedelta

import database.db as db_module
from services.analytics_service import get_task_analytics


def test_total_and_completed_tasks(user_id, add_task):
    add_task(2, status="completed")
    add_task(3, status="pending")

    result = get_task_analytics(user_id)

    assert result["total_tasks"] == 2
    assert result["completed_tasks"] == 1


def test_pending_and_in_progress_tasks(user_id, add_task):
    add_task(2, status="pending")
    add_task(3, status="in_progress")
    add_task(1, status="completed")

    result = get_task_analytics(user_id)

    assert result["pending_tasks"] == 1
    assert result["in_progress_tasks"] == 1


def test_overdue_tasks(user_id, course_id, add_task):
    add_task(2, status="completed")

    connection = db_module.get_connection()
    try:
        connection.execute(
            """INSERT INTO tasks
               (user_id, course_id, title, task_type, due_date,
                importance, estimated_effort, status)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                user_id, course_id, "Overdue Task", "assignment",
                (date.today() - timedelta(days=1)).isoformat(),
                3, 2, "pending"
            )
        )
        connection.commit()
    finally:
        connection.close()

    result = get_task_analytics(user_id)

    assert result["overdue_tasks"] == 1


def test_completion_percentage(user_id, add_task):
    add_task(2, status="completed")
    add_task(3, status="completed")
    add_task(2, status="pending")
    add_task(1, status="pending")

    result = get_task_analytics(user_id)

    assert result["completion_percentage"] == 50.0


def test_course_wise_progress(user_id, add_task):
    add_task(2, status="completed")
    add_task(3, status="pending")

    result = get_task_analytics(user_id)

    assert result["course_progress"]["Test Course"]["total"] == 2
    assert result["course_progress"]["Test Course"]["completed"] == 1
