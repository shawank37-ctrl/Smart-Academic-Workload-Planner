"""Create the assignment's demonstration dataset in the local SQLite database.

Run from the project root with: python -m database.seed_data
The script is safe to run more than once: it skips demo accounts that already
contain courses, so it does not duplicate their sample records.
"""
from datetime import date, timedelta

from database.db import initialize_database
from repositories.user_repository import get_user_by_username
from services.auth_service import register_user
from services.course_service import add_course, list_courses
from services.task_service import add_task
from repositories.availability_repository import set_availability
from services.dependency_service import create_task_dependency

DEMO_PASSWORD = "DemoPass123!"
COURSES = [
    ("Discrete Mathematics", "MTH201"),
    ("Data Structures", "CSC202"),
    ("Database Systems", "CSC203"),
    ("Software Engineering", "CSC204"),
    ("Computer Networks", "CSC205"),
    ("Operating Systems", "CSC206"),
]
TASK_TYPES = ["Assignment", "Quiz", "Exam", "Project", "Presentation"]
TASK_TITLES = [
    "Chapter Review", "Quiz Preparation", "Assignment 1", "Lab Exercise",
    "Midterm Revision", "Project Milestone", "Presentation Draft", "Final Practice",
]


def ensure_demo_user(username):
    user = get_user_by_username(username)
    if user:
        user_id = int(user["user_id"])
    else:
        user_id = int(register_user(username, DEMO_PASSWORD))
    if list_courses(user_id):
        print(f"Skipped {username}: sample courses already exist.")
        return

    task_ids_by_course = []
    for course_index, (course_name, course_code) in enumerate(COURSES):
        course_id = add_course(user_id, course_name, course_code)
        course_task_ids = []
        for task_index, title in enumerate(TASK_TITLES):
            due = date.today() + timedelta(days=2 + ((course_index * 5 + task_index * 3) % 35))
            task_id = add_task(
                user_id=user_id,
                course_id=course_id,
                title=f"{title} — {course_name}",
                description="Demonstration task. Replace with your own academic work.",
                task_type=TASK_TYPES[task_index % len(TASK_TYPES)],
                due_date=due,
                importance=1 + ((course_index + task_index) % 5),
                estimated_effort=float(1 + (task_index % 4)),
            )
            course_task_ids.append(task_id)
        task_ids_by_course.append(course_task_ids)

    for day, hours in zip(
        ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"],
        [2, 2, 2, 2, 1, 3, 3],
    ):
        set_availability(user_id, day, hours)

    # Demonstrate prerequisite -> dependent direction within the first course.
    create_task_dependency(user_id, task_ids_by_course[0][0], task_ids_by_course[0][1])
    print(f"Seeded {username}: 6 courses, 48 tasks and weekly availability.")


def main():
    initialize_database()
    ensure_demo_user("demo_student_one")
    ensure_demo_user("demo_student_two")
    print("Demo data setup complete.")
    print("Demo password for newly created accounts: " + DEMO_PASSWORD)


if __name__ == "__main__":
    main()
