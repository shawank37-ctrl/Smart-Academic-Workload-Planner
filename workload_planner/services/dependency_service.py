import sqlite3

from repositories.task_repository import (
    add_dependency,
    get_dependencies,
    get_prerequisites
)


def _has_path(start_task_id, target_task_id, dependencies):
    """Check whether a dependency path exists using DFS."""

    graph = {}

    for dependency in dependencies:
        prerequisite = dependency["prerequisite_task_id"]
        dependent = dependency["dependent_task_id"]

        graph.setdefault(prerequisite, []).append(dependent)

    visited = set()
    stack = [start_task_id]

    while stack:
        current = stack.pop()

        if current == target_task_id:
            return True

        if current in visited:
            continue

        visited.add(current)
        stack.extend(graph.get(current, []))

    return False


def create_task_dependency(user_id, prerequisite_task_id, dependent_task_id):
    """Create a dependency after validating it."""

    if prerequisite_task_id == dependent_task_id:
        raise ValueError("A task cannot depend on itself.")

    dependencies = get_dependencies(user_id)

    if _has_path(dependent_task_id, prerequisite_task_id, dependencies):
        raise ValueError("Circular dependency is not allowed.")

    try:
        return add_dependency(
            user_id,
            prerequisite_task_id,
            dependent_task_id
        )
    except sqlite3.IntegrityError:
        raise ValueError(
            "Invalid or duplicate dependency. Check that both tasks belong to you."
        )


def list_task_dependencies(user_id):
    return get_dependencies(user_id)


def validate_task_completion(user_id, task_id):
    """Prevent completion when prerequisite tasks are incomplete."""

    prerequisites = get_prerequisites(user_id, task_id)

    incomplete = [
        task["title"]
        for task in prerequisites
        if task["status"] != "completed"
    ]

    if incomplete:
        names = ", ".join(incomplete)
        raise ValueError(
            f"Cannot complete this task. Complete these prerequisite tasks first: {names}"
        )

    return True
