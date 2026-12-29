from database.db import get_connection


def create_user(username, password_hash):
    connection = get_connection()
    try:
        cursor = connection.execute(
            "INSERT INTO users (username, password_hash) VALUES (?, ?)",
            (username, password_hash)
        )
        connection.commit()
        return cursor.lastrowid
    finally:
        connection.close()


def get_user_by_username(username):
    connection = get_connection()
    try:
        return connection.execute(
            "SELECT * FROM users WHERE username = ? COLLATE NOCASE",
            (username,)
        ).fetchone()
    finally:
        connection.close()


def get_user_by_id(user_id):
    connection = get_connection()
    try:
        return connection.execute(
            "SELECT user_id, username, role FROM users WHERE user_id = ?",
            (user_id,)
        ).fetchone()
    finally:
        connection.close()
