from services.workload_service import calculate_workload


def test_workload_with_available_capacity(user_id, add_task, add_availability):
    add_task(5)
    add_availability("Monday", 10)

    result = calculate_workload(user_id)

    assert result["total_task_hours"] == 5
    assert result["total_available_hours"] == 10
    assert result["remaining_hours"] == 5
    assert result["overload_hours"] == 0
    assert result["is_overloaded"] is False


def test_workload_when_overloaded(user_id, add_task, add_availability):
    add_task(8)
    add_availability("Monday", 5)

    result = calculate_workload(user_id)

    assert result["total_task_hours"] == 8
    assert result["total_available_hours"] == 5
    assert result["remaining_hours"] == 0
    assert result["overload_hours"] == 3
    assert result["is_overloaded"] is True


def test_completed_tasks_are_excluded(user_id, add_task, add_availability):
    add_task(5, status="completed")
    add_task(3, status="pending")
    add_availability("Monday", 6)

    result = calculate_workload(user_id)

    assert result["total_task_hours"] == 3
    assert result["total_available_hours"] == 6
    assert result["remaining_hours"] == 3
    assert result["is_overloaded"] is False


def test_workload_with_no_tasks(user_id, add_availability):
    add_availability("Monday", 7)

    result = calculate_workload(user_id)

    assert result["total_task_hours"] == 0
    assert result["total_available_hours"] == 7
    assert result["remaining_hours"] == 7
    assert result["overload_hours"] == 0
    assert result["is_overloaded"] is False


def test_workload_with_no_availability(user_id, add_task):
    add_task(4)

    result = calculate_workload(user_id)

    assert result["total_task_hours"] == 4
    assert result["total_available_hours"] == 0
    assert result["remaining_hours"] == 0
    assert result["overload_hours"] == 4
    assert result["is_overloaded"] is True
