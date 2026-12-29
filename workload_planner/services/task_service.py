from datetime import date
from repositories.task_repository import create_task, get_tasks, update_task_status, delete_task, update_task_details
from services.priority_service import calculate_task_priority
from services.dependency_service import validate_task_completion

VALID_TYPES = ["Assignment", "Quiz", "Exam", "Project", "Presentation"]
VALID_STATUSES = ["pending", "in_progress", "completed"]

def add_task(user_id, course_id, title, description, task_type, due_date, importance, estimated_effort):
    title = (title or "").strip()
    if not title:
        raise ValueError("Task title is required.")

    if task_type not in VALID_TYPES:
        raise ValueError("Invalid task type.")

    if not 1 <= int(importance) <= 5:
        raise ValueError("Importance must be between 1 and 5.")

    if not 1 <= float(estimated_effort) <= 100:
        raise ValueError("Estimated effort must be between 1 and 100 hours.")

    if isinstance(due_date, date):
        due_date = due_date.isoformat()

    return create_task(
        user_id, course_id, title, description or "",
        task_type, due_date, int(importance), float(estimated_effort)
    )

def list_tasks(user_id):
    tasks = get_tasks(user_id)
    result = []

    for task in tasks:
        item = dict(task)
        priority_data = calculate_task_priority(
            item["due_date"],
            item["importance"],
            min(5, max(1, round(item["estimated_effort"])))
        )
        item.update(priority_data)
        result.append(item)

    return result

def change_task_status(user_id, task_id, status):
    if status not in VALID_STATUSES:
        raise ValueError("Invalid task status.")

    if status == "completed":
        validate_task_completion(user_id, task_id)

    if not update_task_status(user_id, task_id, status):
        raise ValueError("Task not found.")

    return True

def remove_task(user_id, task_id):
    if not delete_task(user_id, task_id):
        raise ValueError("Task not found.")
    return True


def edit_task(user_id, task_id, course_id, title, description, task_type, due_date, importance, estimated_effort):
    """Update editable task details without changing its current status."""
    title = (title or "").strip()
    if not title:
        raise ValueError("Task title is required.")
    if task_type not in VALID_TYPES:
        raise ValueError("Invalid task type.")
    if not 1 <= int(importance) <= 5:
        raise ValueError("Importance must be between 1 and 5.")
    if not 1 <= float(estimated_effort) <= 100:
        raise ValueError("Estimated effort must be between 1 and 100 hours.")
    if isinstance(due_date, date):
        due_date = due_date.isoformat()

    if not update_task_details(
        user_id, task_id, course_id, title, description or "", task_type,
        due_date, int(importance), float(estimated_effort)
    ):
        raise ValueError("Task not found.")
    return True
