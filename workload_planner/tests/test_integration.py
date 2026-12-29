"""Integration checks for multi-step user workflows."""

from repositories.user_repository import get_user_by_username
from services.auth_service import login_user, register_user, verify_token
from services.course_service import add_course, list_courses
from services.task_service import add_task, list_tasks, change_task_status
from services.dependency_service import create_task_dependency


def test_register_login_and_retrieve_protected_user(test_database):
    register_user("integration_student", "Student123!")
    session = login_user("integration_student", "Student123!")
    user = get_user_by_username("integration_student")
    authenticated_user = verify_token(session["token"])

    assert session["token"]
    assert session["user_id"] == user["user_id"]
    assert authenticated_user["username"] == "integration_student"


def test_course_and_task_persist_for_owner_only(user_id, test_database):
    course_id = add_course(user_id, "Integration Mathematics", "INT201")
    task_id = add_task(
        user_id, course_id, "Integration Quiz", "test", "Quiz",
        "2026-12-30", 3, 2
    )
    register_user("second_integration_user", "Student123!")
    other_user_id = get_user_by_username("second_integration_user")["user_id"]

    assert len(list_courses(user_id)) == 1
    assert any(task["task_id"] == task_id for task in list_tasks(user_id))
    assert list_courses(other_user_id) == []
    assert list_tasks(other_user_id) == []


def test_dependency_workflow_updates_readiness_after_prerequisite(user_id, add_task):
    prerequisite_id = add_task(1, title="Prepare Chapter")
    dependent_id = add_task(1, title="Attempt Quiz")
    create_task_dependency(user_id, prerequisite_id, dependent_id)

    change_task_status(user_id, prerequisite_id, "completed")
    change_task_status(user_id, dependent_id, "completed")

    completed_ids = {
        task["task_id"] for task in list_tasks(user_id)
        if task["status"] == "completed"
    }
    assert prerequisite_id in completed_ids
    assert dependent_id in completed_ids
