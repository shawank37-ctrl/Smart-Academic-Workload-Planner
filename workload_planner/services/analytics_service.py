from datetime import date

from repositories.task_repository import get_tasks


def get_task_analytics(user_id):
    tasks = get_tasks(user_id)
    today = date.today()

    total_tasks = len(tasks)

    completed = [
        task for task in tasks
        if task["status"] == "completed"
    ]

    pending = [
        task for task in tasks
        if task["status"] == "pending"
    ]

    in_progress = [
        task for task in tasks
        if task["status"] == "in_progress"
    ]

    overdue = [
        task for task in tasks
        if task["status"] != "completed"
        and date.fromisoformat(task["due_date"]) < today
    ]

    completion_percentage = (
        round((len(completed) / total_tasks) * 100, 2)
        if total_tasks > 0 else 0
    )

    course_progress = {}

    for task in tasks:
        course_name = task["course_name"]

        if course_name not in course_progress:
            course_progress[course_name] = {
                "total": 0,
                "completed": 0
            }

        course_progress[course_name]["total"] += 1

        if task["status"] == "completed":
            course_progress[course_name]["completed"] += 1

    return {
        "total_tasks": total_tasks,
        "completed_tasks": len(completed),
        "pending_tasks": len(pending),
        "in_progress_tasks": len(in_progress),
        "overdue_tasks": len(overdue),
        "completion_percentage": completion_percentage,
        "course_progress": course_progress
    }
