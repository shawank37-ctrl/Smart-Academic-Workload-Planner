import pytest

from services.auth_service import register_user, login_user
from repositories.user_repository import get_user_by_username
from werkzeug.security import check_password_hash


def test_user_registration_success(test_database):
    user_id = register_user("new_student", "Student123!")
    assert user_id is not None


def test_username_whitespace_is_removed(test_database):
    register_user("  clean_student  ", "Student123!")
    user = get_user_by_username("clean_student")
    assert user is not None


def test_duplicate_username_rejected(test_database):
    register_user("duplicate_student", "Student123!")

    with pytest.raises(ValueError, match="Username already exists"):
        register_user("duplicate_student", "Another123!")


def test_weak_password_rejected(test_database):
    with pytest.raises(ValueError, match="at least 8 characters"):
        register_user("weak_student", "123")


def test_password_is_stored_as_hash(test_database):
    register_user("hash_student", "Student123!")
    user = get_user_by_username("hash_student")

    assert user["password_hash"] != "Student123!"
    assert check_password_hash(
        user["password_hash"], "Student123!"
    )


def test_login_with_correct_and_incorrect_password(test_database):
    register_user("login_student", "Student123!")

    result = login_user("login_student", "Student123!")

    assert result["user_id"] is not None
    assert result["token"]

    with pytest.raises(ValueError, match="Invalid username or password"):
        login_user("login_student", "WrongPassword!")

