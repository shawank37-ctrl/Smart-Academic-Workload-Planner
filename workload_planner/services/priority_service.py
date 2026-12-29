from datetime import date, datetime

def calculate_urgency(due_date):
    if isinstance(due_date, str):
        due_date = date.fromisoformat(due_date)
    elif isinstance(due_date, datetime):
        due_date = due_date.date()

    remaining_days = (due_date - date.today()).days

    if remaining_days <= 0:
        return 5
    elif remaining_days <= 2:
        return 4
    elif remaining_days <= 4:
        return 3
    elif remaining_days <= 7:
        return 2
    return 1


def calculate_priority(urgency, importance, effort):
    values = [urgency, importance, effort]

    if any(not isinstance(value, (int, float)) for value in values):
        raise ValueError("Priority values must be numeric.")

    if any(value < 1 or value > 5 for value in values):
        raise ValueError("Urgency, importance and effort must be between 1 and 5.")

    priority = (0.50 * urgency + 0.30 * importance + 0.20 * effort) * 20

    return round(priority, 2)


def get_priority_level(priority):
    if priority >= 80:
        return "High"
    elif priority >= 50:
        return "Medium"
    return "Low"


def calculate_task_priority(due_date, importance, effort):
    urgency = calculate_urgency(due_date)
    priority = calculate_priority(urgency, importance, effort)

    return {
        "urgency": urgency,
        "importance": importance,
        "effort": effort,
        "priority": priority,
        "level": get_priority_level(priority)
    }
