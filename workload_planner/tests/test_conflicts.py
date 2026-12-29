from services.conflict_service import detect_deadline_conflicts


def test_detects_deadline_conflict(
    user_id, add_task, add_availability
):
    add_task(6)
    add_availability("Monday", 2)
    add_availability("Tuesday", 2)

    results = detect_deadline_conflicts(
        user_id, today="2026-12-14"
    )

    assert len(results) == 1
    assert results[0]["required_hours"] == 6
    assert results[0]["available_hours"] == 4
    assert results[0]["overload_hours"] == 2
    assert results[0]["is_conflict"] is True


def test_no_conflict_when_capacity_is_sufficient(
    user_id, add_task, add_availability
):
    add_task(3)
    add_availability("Monday", 2)
    add_availability("Tuesday", 2)

    results = detect_deadline_conflicts(
        user_id, today="2026-12-14"
    )

    assert results[0]["is_conflict"] is False
    assert results[0]["overload_hours"] == 0


def test_completed_tasks_are_excluded(
    user_id, add_task, add_availability
):
    add_task(8, status="completed")
    add_task(2, status="pending")
    add_availability("Monday", 2)

    results = detect_deadline_conflicts(
        user_id, today="2026-12-14"
    )

    assert results[0]["required_hours"] == 2
    assert results[0]["is_conflict"] is False


def test_multiple_tasks_are_counted(
    user_id, add_task, add_availability
):
    add_task(3, title="Assignment")
    add_task(4, title="Project")
    add_availability("Monday", 2)
    add_availability("Tuesday", 2)

    results = detect_deadline_conflicts(
        user_id, today="2026-12-14"
    )

    assert results[0]["task_count"] == 2
    assert results[0]["required_hours"] == 7
    assert results[0]["overload_hours"] == 3


def test_no_tasks_returns_empty_list(user_id):
    results = detect_deadline_conflicts(
        user_id, today="2026-12-14"
    )

    assert results == []

def test_missing_availability_raises_error(user_id, add_task):
    import pytest

    add_task(5)

    with pytest.raises(ValueError, match="Please set your weekly availability"):
        detect_deadline_conflicts(
            user_id, today="2026-12-14"
        )


def test_dependency_chain_deadline_conflict_is_reported(user_id, add_task, add_availability):
    from services.dependency_service import create_task_dependency
    from services.conflict_service import detect_dependency_deadline_conflicts

    prerequisite = add_task(4, title="Prerequisite Work")
    dependent = add_task(3, title="Dependent Quiz")
    import database.db as db_module
    connection = db_module.get_connection()
    try:
        connection.execute("UPDATE tasks SET due_date = ? WHERE task_id = ?", ("2026-12-20", prerequisite))
        connection.execute("UPDATE tasks SET due_date = ? WHERE task_id = ?", ("2026-12-20", dependent))
        connection.commit()
    finally:
        connection.close()

    create_task_dependency(user_id, prerequisite, dependent)
    add_availability("Monday", 1)
    results = detect_dependency_deadline_conflicts(user_id, today="2026-12-14")
    assert len(results) == 1
    assert results[0]["required_hours"] == 7
    assert results[0]["is_conflict"] is True
