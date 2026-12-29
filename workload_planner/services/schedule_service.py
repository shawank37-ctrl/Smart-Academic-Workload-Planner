from datetime import date, timedelta

from services.task_service import list_tasks
from services.dependency_service import list_task_dependencies
from repositories.availability_repository import get_availability


def generate_study_schedule(user_id, start_date=None, days=7):
    """Generate a dependency-aware study schedule for the next 7 days."""

    if not isinstance(days, int) or not 1 <= days <= 31:
        raise ValueError("Schedule days must be between 1 and 31.")

    if start_date is None:
        start_date = date.today()
    elif isinstance(start_date, str):
        start_date = date.fromisoformat(start_date)

    end_date = start_date + timedelta(days=days - 1)

    tasks = list_tasks(user_id)
    availability = get_availability(user_id)
    dependencies = list_task_dependencies(user_id)

    task_lookup = {task["task_id"]: task for task in tasks}

    incomplete_tasks = [
        task for task in tasks
        if task["status"] != "completed"
        and start_date <= date.fromisoformat(task["due_date"]) <= end_date
    ]

    daily_hours = {
        item["day"]: float(item["available_hours"])
        for item in availability
    }

    remaining = {
        task["task_id"]: float(task["estimated_effort"])
        for task in incomplete_tasks
    }

    completion_dates = {}
    allocations = []

    for offset in range(days):
        current_day = start_date + timedelta(days=offset)
        day_name = current_day.strftime("%A")
        capacity = daily_hours.get(day_name, 0.0)
        day_allocations = []

        while capacity > 0:
            candidates = []

            for task in incomplete_tasks:
                task_id = task["task_id"]

                if remaining[task_id] <= 0:
                    continue

                # Never place a task on a day after its own deadline.
                if date.fromisoformat(task["due_date"]) < current_day:
                    continue

                prerequisites = [
                    dependency["prerequisite_task_id"]
                    for dependency in dependencies
                    if dependency["dependent_task_id"] == task_id
                ]

                ready = True

                for prerequisite_id in prerequisites:
                    prerequisite = task_lookup.get(prerequisite_id)

                    if prerequisite is None:
                        ready = False
                        break

                    if prerequisite["status"] == "completed":
                        continue

                    prerequisite_completion = completion_dates.get(
                        prerequisite_id
                    )

                    if (
                        prerequisite_completion is None
                        or prerequisite_completion >= current_day
                    ):
                        ready = False
                        break

                if ready:
                    candidates.append(task)

            if not candidates:
                break

            candidates.sort(
                key=lambda task: (
                    date.fromisoformat(task["due_date"]),
                    -float(task.get("priority", 0))
                )
            )

            selected = candidates[0]
            task_id = selected["task_id"]

            allocated = min(capacity, remaining[task_id])

            day_allocations.append({
                "task_id": task_id,
                "title": selected["title"],
                "allocated_hours": round(allocated, 2),
                "priority": selected.get("priority", 0)
            })

            remaining[task_id] = round(
                remaining[task_id] - allocated, 2
            )
            capacity = round(capacity - allocated, 2)

            if remaining[task_id] <= 0:
                remaining[task_id] = 0
                completion_dates[task_id] = current_day

        allocations.append({
            "date": current_day.isoformat(),
            "day": day_name,
            "available_hours": daily_hours.get(day_name, 0.0),
            "scheduled_hours": round(
                sum(item["allocated_hours"] for item in day_allocations),
                2
            ),
            "tasks": day_allocations
        })

    unscheduled = []

    for task in incomplete_tasks:
        task_id = task["task_id"]

        if remaining[task_id] <= 0:
            continue

        prerequisites = [
            dependency["prerequisite_task_id"]
            for dependency in dependencies
            if dependency["dependent_task_id"] == task_id
        ]

        blocked = any(
            prerequisite_id not in completion_dates
            and task_lookup.get(prerequisite_id, {}).get("status") != "completed"
            for prerequisite_id in prerequisites
        )

        unscheduled.append({
            "task_id": task_id,
            "title": task["title"],
            "remaining_hours": round(remaining[task_id], 2),
            "reason": (
                "Waiting for prerequisite task(s)."
                if blocked
                else "Insufficient available hours before the deadline."
            )
        })

    return {
        "start_date": start_date.isoformat(),
        "end_date": end_date.isoformat(),
        "daily_schedule": allocations,
        "unscheduled_tasks": unscheduled
    }

