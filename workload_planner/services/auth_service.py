import os
import jwt
from dotenv import load_dotenv
from datetime import datetime, timedelta, timezone
from werkzeug.security import generate_password_hash, check_password_hash
from repositories.user_repository import create_user, get_user_by_username, get_user_by_id

load_dotenv()

SECRET_KEY = os.getenv(
    "JWT_SECRET",
    "local-development-secret-change-before-sharing"
)
ALGORITHM = "HS256"
TOKEN_HOURS = 12


def register_user(username, password):
    username = (username or "").strip()

    if len(username) < 3:
        raise ValueError("Username must contain at least 3 characters.")

    if not password or len(password) < 8:
        raise ValueError("Password must contain at least 8 characters.")

    if get_user_by_username(username):
        raise ValueError("Username already exists.")

    password_hash = generate_password_hash(password)
    return create_user(username, password_hash)


def login_user(username, password):
    user = get_user_by_username((username or "").strip())

    if not user or not check_password_hash(
        user["password_hash"], password or ""
    ):
        raise ValueError("Invalid username or password.")

    now = datetime.now(timezone.utc)

    payload = {
        "sub": str(user["user_id"]),
        "iat": now,
        "exp": now + timedelta(hours=TOKEN_HOURS)
    }

    token = jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)

    return {
        "token": token,
        "user_id": user["user_id"],
        "username": user["username"]
    }


def verify_token(token):
    if not token or not isinstance(token, str):
        raise ValueError("Authentication token is required.")

    try:
        payload = jwt.decode(
            token,
            SECRET_KEY,
            algorithms=[ALGORITHM]
        )

        user = get_user_by_id(int(payload["sub"]))

        if not user:
            raise ValueError("User account does not exist.")

        return dict(user)

    except (jwt.InvalidTokenError, KeyError, TypeError, ValueError) as error:
        raise ValueError(
            "Invalid or expired authentication token."
        ) from error


def logout_user():
    return True
