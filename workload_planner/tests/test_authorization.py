from datetime import datetime, timedelta, timezone

import jwt
import pytest

from services import auth_service
from services.auth_service import register_user, login_user, verify_token


def test_valid_token_is_accepted(test_database):
    register_user("jwt_student", "Student123!")
    result = login_user("jwt_student", "Student123!")

    user = verify_token(result["token"])

    assert user["username"] == "jwt_student"


def test_expired_token_is_rejected(user_id):
    payload = {
        "sub": str(user_id),
        "iat": datetime.now(timezone.utc) - timedelta(hours=2),
        "exp": datetime.now(timezone.utc) - timedelta(hours=1)
    }

    token = jwt.encode(
        payload,
        auth_service.SECRET_KEY,
        algorithm=auth_service.ALGORITHM
    )

    with pytest.raises(ValueError, match="Invalid or expired"):
        verify_token(token)


def test_invalid_signature_is_rejected(test_database):
    register_user("signature_student", "Student123!")
    result = login_user("signature_student", "Student123!")

    token = jwt.encode(
        {
            "sub": str(result["user_id"]),
            "exp": datetime.now(timezone.utc) + timedelta(hours=1)
        },
        "incorrect-test-secret-key-with-more-than-32-bytes",
        algorithm="HS256"
    )

    with pytest.raises(ValueError, match="Invalid or expired"):
        verify_token(token)


def test_empty_token_is_rejected():
    with pytest.raises(ValueError, match="token is required"):
        verify_token("")


def test_malformed_token_is_rejected():
    with pytest.raises(ValueError, match="Invalid or expired"):
        verify_token("this-is-not-a-valid-jwt")


