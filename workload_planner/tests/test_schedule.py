import pytest

from services.schedule_service import generate_study_schedule


def test_schedule_is_generated(user_id, add_task, add_availability):
    add_task(2, title="Assignment")
    add_availability("Monday", 3)

    result = generate_study_schedule(
        user_id,
        start_date="2026-12-14",
        days=7
    )

    assert len(result["daily_schedule"]) == 7
    assert result["daily_schedule"][0]["scheduled_hours"] == 2


def test_daily_capacity_is_not_exceeded(user_id, add_task, add_availability):
    add_task(5, title="Large Assignment")
    add_availability("Monday", 2)

    result = generate_study_schedule(
        user_id,
        start_date="2026-12-14",
        days=7
    )

    monday = result["daily_schedule"][0]

    assert monday["scheduled_hours"] <= monday["available_hours"]


def test_completed_task_is_not_scheduled(user_id, add_task, add_availability):
    add_task(2, status="completed", title="Completed Assignment")
    add_availability("Monday", 3)

    result = generate_study_schedule(
        user_id,
        start_date="2026-12-14",
        days=7
    )

    assert result["daily_schedule"][0]["scheduled_hours"] == 0


def test_incomplete_prerequisite_blocks_dependent_task(
    user_id, add_task, add_availability
):
    from services.dependency_service import create_task_dependency

    prerequisite = add_task(2, title="Assignment")
    dependent = add_task(2, title="Presentation")

    create_task_dependency(user_id, prerequisite, dependent)
    add_availability("Monday", 4)
    add_availability("Tuesday", 2)

    result = generate_study_schedule(
        user_id,
        start_date="2026-12-14",
        days=7
    )

    scheduled_ids = {
        task["task_id"]
        for day in result["daily_schedule"]
        for task in day["tasks"]
    }

    assert prerequisite in scheduled_ids
    assert dependent in scheduled_ids


def test_insufficient_hours_report_task_as_unscheduled(
    user_id, add_task, add_availability
):
    add_task(5, title="Large Project")
    add_availability("Monday", 2)

    result = generate_study_schedule(
        user_id,
        start_date="2026-12-14",
        days=7
    )

    assert len(result["unscheduled_tasks"]) == 1
    assert result["unscheduled_tasks"][0]["remaining_hours"] == 3


def test_invalid_schedule_duration_is_rejected(user_id):
    with pytest.raises(ValueError):
        generate_study_schedule(user_id, days=0)


def test_overdue_task_is_not_scheduled(user_id, add_task, add_availability):
    import database.db as db_module

    task_id = add_task(2, title="Overdue Assignment")

    connection = db_module.get_connection()
    try:
        connection.execute(
            "UPDATE tasks SET due_date = ? WHERE task_id = ? AND user_id = ?",
            ("2026-12-13", task_id, user_id)
        )
        connection.commit()
    finally:
        connection.close()

    add_availability("Monday", 3)

    result = generate_study_schedule(
        user_id,
        start_date="2026-12-14",
        days=7
    )

    scheduled_ids = [
        task["task_id"]
        for day in result["daily_schedule"]
        for task in day["tasks"]
    ]

    assert task_id not in scheduled_ids


def test_task_after_schedule_window_is_not_scheduled(
    user_id, add_task, add_availability
):
    import database.db as db_module

    task_id = add_task(2, title="Future Assignment")

    connection = db_module.get_connection()
    try:
        connection.execute(
            "UPDATE tasks SET due_date = ? WHERE task_id = ? AND user_id = ?",
            ("2026-12-21", task_id, user_id)
        )
        connection.commit()
    finally:
        connection.close()

    add_availability("Monday", 3)

    result = generate_study_schedule(
        user_id,
        start_date="2026-12-14",
        days=7
    )

    scheduled_ids = [
        task["task_id"]
        for day in result["daily_schedule"]
        for task in day["tasks"]
    ]

    assert task_id not in scheduled_ids


def test_dependent_task_is_not_scheduled_after_its_deadline(user_id, add_task, add_availability):
    from services.dependency_service import create_task_dependency
    import database.db as db_module

    prerequisite = add_task(2, title="Prerequisite")
    dependent = add_task(2, title="Dependent")
    connection = db_module.get_connection()
    try:
        connection.execute("UPDATE tasks SET due_date = ? WHERE task_id = ?", ("2026-12-22", prerequisite))
        connection.execute("UPDATE tasks SET due_date = ? WHERE task_id = ?", ("2026-12-21", dependent))
        connection.commit()
    finally:
        connection.close()

    create_task_dependency(user_id, prerequisite, dependent)
    add_availability("Monday", 4)
    result = generate_study_schedule(user_id, start_date="2026-12-21", days=3)
    scheduled_ids = {task["task_id"] for day in result["daily_schedule"] for task in day["tasks"]}
    assert dependent not in scheduled_ids
    assert any(item["task_id"] == dependent for item in result["unscheduled_tasks"])
