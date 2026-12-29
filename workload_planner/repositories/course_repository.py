from database.db import get_connection

def create_course(user_id, course_name, course_code):
    connection = get_connection()
    try:
        cursor = connection.execute(
            "INSERT INTO courses (user_id, course_name, course_code) VALUES (?, ?, ?)",
            (user_id, course_name, course_code)
        )
        connection.commit()
        return cursor.lastrowid
    finally:
        connection.close()

def get_courses(user_id):
    connection = get_connection()
    try:
        return connection.execute(
            "SELECT * FROM courses WHERE user_id = ? ORDER BY course_name",
            (user_id,)
        ).fetchall()
    finally:
        connection.close()

def delete_course(user_id, course_id):
    connection = get_connection()
    try:
        cursor = connection.execute(
            "DELETE FROM courses WHERE user_id = ? AND course_id = ?",
            (user_id, course_id)
        )
        connection.commit()
        return cursor.rowcount > 0
    finally:
        connection.close()


def update_course(user_id, course_id, course_name, course_code):
    connection = get_connection()
    try:
        cursor = connection.execute(
            """
            UPDATE courses
            SET course_name = ?, course_code = ?
            WHERE user_id = ? AND course_id = ?
            """,
            (course_name, course_code, user_id, course_id)
        )
        connection.commit()
        return cursor.rowcount > 0
    finally:
        connection.close()
