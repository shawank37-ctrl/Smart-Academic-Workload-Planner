import pytest
import database.db as db_module


@pytest.fixture
def test_database(tmp_path, monkeypatch):
    test_db_path = tmp_path / "test_workload.db"

    monkeypatch.setattr(db_module, "DATABASE_PATH", test_db_path)
    db_module.initialize_database()

    return test_db_path


@pytest.fixture
def user_id(test_database):
    connection = db_module.get_connection()
    try:
        cursor = connection.execute(
            "INSERT INTO users (username, password_hash) VALUES (?, ?)",
            ("test_student", "test_hash")
        )
        connection.commit()
        return cursor.lastrowid
    finally:
        connection.close()


@pytest.fixture
def course_id(test_database, user_id):
    connection = db_module.get_connection()
    try:
        cursor = connection.execute(
            """INSERT INTO courses (user_id, course_name, course_code)
               VALUES (?, ?, ?)""",
            (user_id, "Test Course", "TEST101")
        )
        connection.commit()
        return cursor.lastrowid
    finally:
        connection.close()


@pytest.fixture
def add_task(test_database, user_id, course_id):
    def _add_task(effort, status="pending", title="Test Task"):
        connection = db_module.get_connection()
        try:
            cursor = connection.execute(
                """INSERT INTO tasks
                   (user_id, course_id, title, task_type, due_date,
                    importance, estimated_effort, status)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                (
                    user_id, course_id, title, "assignment",
                    "2026-12-20", 3, effort, status
                )
            )
            connection.commit()
            return cursor.lastrowid
        finally:
            connection.close()

    return _add_task


@pytest.fixture
def add_availability(test_database, user_id):
    def _add_availability(day, hours):
        connection = db_module.get_connection()
        try:
            connection.execute(
                """INSERT INTO availability
                   (user_id, day, available_hours)
                   VALUES (?, ?, ?)""",
                (user_id, day, hours)
            )
            connection.commit()
        finally:
            connection.close()

    return _add_availability
