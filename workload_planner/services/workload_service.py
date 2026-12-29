from repositories.task_repository import get_tasks
from repositories.availability_repository import get_availability


def calculate_workload(user_id):
    tasks = get_tasks(user_id)
    availability = get_availability(user_id)

    total_task_hours = sum(
        float(task["estimated_effort"])
        for task in tasks
        if task["status"] != "completed"
    )

    total_available_hours = sum(
        float(day["available_hours"])
        for day in availability
    )

    difference = total_available_hours - total_task_hours

    return {
        "total_task_hours": round(total_task_hours, 2),
        "total_available_hours": round(total_available_hours, 2),
        "remaining_hours": round(max(0, difference), 2),
        "overload_hours": round(max(0, -difference), 2),
        "is_overloaded": difference < 0
    }
 