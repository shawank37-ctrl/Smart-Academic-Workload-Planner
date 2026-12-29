from datetime import date, timedelta

from repositories.task_repository import get_tasks
from repositories.availability_repository import get_availability


def detect_deadline_conflicts(user_id, today=None):
    if today is None:
        today = date.today()
    elif isinstance(today, str):
        today = date.fromisoformat(today)

    tasks = get_tasks(user_id)

    incomplete_tasks = [
        task for task in tasks
        if task["status"] != "completed"
    ]

    if not incomplete_tasks:
        return []

    availability = get_availability(user_id)

    if not availability:
        raise ValueError(
            "Please set your weekly availability before checking deadline conflicts."
        )

    daily_hours = {
        item["day"]: float(item["available_hours"])
        for item in availability
    }

    deadlines = sorted({
        date.fromisoformat(task["due_date"])
        for task in incomplete_tasks
    })

    results = []

    for deadline in deadlines:
        required_tasks = [
            task for task in incomplete_tasks
            if date.fromisoformat(task["due_date"]) <= deadline
        ]

        required_hours = sum(
            float(task["estimated_effort"])
            for task in required_tasks
        )

        available_hours = 0.0
        current_day = today

        while current_day <= deadline:
            day_name = current_day.strftime("%A")
            available_hours += daily_hours.get(day_name, 0.0)
            current_day += timedelta(days=1)

        overload = max(0.0, required_hours - available_hours)

        results.append({
            "deadline": deadline.isoformat(),
            "task_count": len(required_tasks),
            "required_hours": round(required_hours, 2),
            "available_hours": round(available_hours, 2),
            "overload_hours": round(overload, 2),
            "is_conflict": overload > 0
        })

    return results



def detect_dependency_deadline_conflicts(user_id, today=None):
    """Check whether prerequisite chains can fit before each dependent deadline."""
    from services.dependency_service import list_task_dependencies

    if today is None:
        today = date.today()
    elif isinstance(today, str):
        today = date.fromisoformat(today)

    tasks = get_tasks(user_id)
    task_lookup = {task["task_id"]: task for task in tasks}
    dependencies = list_task_dependencies(user_id)
    availability = get_availability(user_id)
    daily_hours = {item["day"]: float(item["available_hours"]) for item in availability}

    prerequisites_by_task = {}
    for edge in dependencies:
        prerequisites_by_task.setdefault(edge["dependent_task_id"], []).append(
            edge["prerequisite_task_id"]
        )

    results = []
    for dependent_id in prerequisites_by_task:
        dependent = task_lookup.get(dependent_id)
        if not dependent or dependent["status"] == "completed":
            continue

        chain_ids = set()
        pending = list(prerequisites_by_task.get(dependent_id, []))
        while pending:
            prerequisite_id = pending.pop()
            if prerequisite_id in chain_ids:
                continue
            chain_ids.add(prerequisite_id)
            pending.extend(prerequisites_by_task.get(prerequisite_id, []))

        incomplete_chain = [
            task_lookup[task_id] for task_id in chain_ids
            if task_id in task_lookup and task_lookup[task_id]["status"] != "completed"
        ]
        required_tasks = incomplete_chain + [dependent]
        required_hours = sum(float(task["estimated_effort"]) for task in required_tasks)
        deadline = date.fromisoformat(dependent["due_date"])

        available_hours = 0.0
        current_day = today
        while current_day <= deadline:
            available_hours += daily_hours.get(current_day.strftime("%A"), 0.0)
            current_day += timedelta(days=1)

        overload = max(0.0, required_hours - available_hours)
        results.append({
            "dependent_task": dependent["title"],
            "prerequisite_tasks": [task["title"] for task in incomplete_chain],
            "deadline": deadline.isoformat(),
            "required_hours": round(required_hours, 2),
            "available_hours": round(available_hours, 2),
            "overload_hours": round(overload, 2),
            "is_conflict": overload > 0,
        })

    return results
