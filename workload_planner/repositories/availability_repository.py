from database.db import get_connection


def set_availability(user_id, day, available_hours):
    if not 0 <= available_hours <= 24:
        raise ValueError("Available hours must be between 0 and 24.")

    connection = get_connection()
    try:
        connection.execute(
            """
            INSERT INTO availability (user_id, day, available_hours)
            VALUES (?, ?, ?)
            ON CONFLICT(user_id, day)
            DO UPDATE SET available_hours = excluded.available_hours
            """,
            (user_id, day, available_hours)
        )
        connection.commit()
        return True
    finally:
        connection.close()


def get_availability(user_id):
    connection = get_connection()
    try:
        rows = connection.execute(
            """
            SELECT day, available_hours
            FROM availability
            WHERE user_id = ?
            ORDER BY day
            """,
            (user_id,)
        ).fetchall()
        return [dict(row) for row in rows]
    finally:
        connection.close()
