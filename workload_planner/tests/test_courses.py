import pytest

import database.db as db_module
from services.course_service import (
    add_course,
    list_courses,
    edit_course,
    remove_course
)


def create_second_user():
    connection = db_module.get_connection()
    try:
        cursor = connection.execute(
            "INSERT INTO users (username, password_hash) VALUES (?, ?)",
            ("second_test_user", "test_hash")
        )
        connection.commit()
        return cursor.lastrowid
    finally:
        connection.close()


def test_create_and_list_course(user_id):
    course_id = add_course(user_id, "Programming", "cs101")

    courses = list_courses(user_id)

    assert course_id > 0
    assert len(courses) == 1
    assert courses[0]["course_code"] == "CS101"


def test_update_course(user_id, course_id):
    result = edit_course(
        user_id, course_id, "Updated Course", "NEW101"
    )

    courses = list_courses(user_id)

    assert result is True
    assert courses[0]["course_name"] == "Updated Course"
    assert courses[0]["course_code"] == "NEW101"


def test_delete_course(user_id, course_id):
    assert remove_course(user_id, course_id) is True
    assert list_courses(user_id) == []


def test_empty_course_validation(user_id):
    with pytest.raises(ValueError):
        add_course(user_id, "", "")


def test_duplicate_course_code_rejected(user_id):
    add_course(user_id, "First Course", "CS101")

    with pytest.raises(ValueError, match="already exists"):
        add_course(user_id, "Second Course", "cs101")


def test_different_users_can_use_same_course_code(user_id):
    second_user_id = create_second_user()

    add_course(user_id, "Course A", "CS101")
    add_course(second_user_id, "Course B", "CS101")

    assert len(list_courses(user_id)) == 1
    assert len(list_courses(second_user_id)) == 1


def test_user_cannot_edit_another_users_course(user_id, course_id):
    second_user_id = create_second_user()

    with pytest.raises(ValueError, match="not allowed"):
        edit_course(
            second_user_id, course_id, "Unauthorized Edit", "NEW101"
        )


def test_user_cannot_delete_another_users_course(user_id, course_id):
    second_user_id = create_second_user()

    with pytest.raises(ValueError, match="not found"):
        remove_course(second_user_id, course_id)

    assert len(list_courses(user_id)) == 1
