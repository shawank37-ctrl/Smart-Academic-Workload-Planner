from database.db import get_connection

def create_task(user_id, course_id, title, description, task_type, due_date, importance, estimated_effort):
    connection = get_connection()
    try:
        cursor = connection.execute(
            """INSERT INTO tasks
            (user_id, course_id, title, description, task_type, due_date, importance, estimated_effort)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
            (user_id, course_id, title, description, task_type, due_date, importance, estimated_effort)
        )
        connection.commit()
        return cursor.lastrowid
    finally:
        connection.close()

def get_tasks(user_id):
    connection = get_connection()
    try:
        return connection.execute(
            """SELECT t.*, c.course_name, c.course_code
            FROM tasks t
            JOIN courses c ON t.course_id = c.course_id
            WHERE t.user_id = ?
            ORDER BY t.due_date""",
            (user_id,)
        ).fetchall()
    finally:
        connection.close()


def update_task_details(user_id, task_id, course_id, title, description, task_type, due_date, importance, estimated_effort):
    connection = get_connection()
    try:
        cursor = connection.execute(
            """UPDATE tasks
               SET course_id = ?, title = ?, description = ?, task_type = ?,
                   due_date = ?, importance = ?, estimated_effort = ?
               WHERE user_id = ? AND task_id = ?""",
            (course_id, title, description, task_type, due_date, importance,
             estimated_effort, user_id, task_id)
        )
        connection.commit()
        return cursor.rowcount > 0
    finally:
        connection.close()


def update_task_status(user_id, task_id, status):
    connection = get_connection()
    try:
        cursor = connection.execute(
            "UPDATE tasks SET status = ? WHERE user_id = ? AND task_id = ?",
            (status, user_id, task_id)
        )
        connection.commit()
        return cursor.rowcount > 0
    finally:
        connection.close()

def delete_task(user_id, task_id):
    connection = get_connection()
    try:
        cursor = connection.execute(
            "DELETE FROM tasks WHERE user_id = ? AND task_id = ?",
            (user_id, task_id)
        )
        connection.commit()
        return cursor.rowcount > 0
    finally:
        connection.close()


def add_dependency(user_id, prerequisite_task_id, dependent_task_id):
    connection = get_connection()
    try:
        cursor = connection.execute(
            """INSERT INTO task_dependencies
               (user_id, prerequisite_task_id, dependent_task_id)
               VALUES (?, ?, ?)""",
            (user_id, prerequisite_task_id, dependent_task_id)
        )
        connection.commit()
        return cursor.lastrowid
    finally:
        connection.close()


def get_dependencies(user_id):
    connection = get_connection()
    try:
        rows = connection.execute(
            """SELECT prerequisite_task_id, dependent_task_id
               FROM task_dependencies
               WHERE user_id = ?""",
            (user_id,)
        ).fetchall()
        return [dict(row) for row in rows]
    finally:
        connection.close()


def get_prerequisites(user_id, dependent_task_id):
    connection = get_connection()
    try:
        rows = connection.execute(
            """SELECT t.task_id, t.title, t.status
               FROM task_dependencies d
               JOIN tasks t
                 ON t.task_id = d.prerequisite_task_id
                AND t.user_id = d.user_id
               WHERE d.user_id = ?
                 AND d.dependent_task_id = ?""",
            (user_id, dependent_task_id)
        ).fetchall()
        return [dict(row) for row in rows]
    finally:
        connection.close()
