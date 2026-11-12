
import sqlite3
from pathlib import Path
from datetime import datetime


# Путь к базе данных
BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "math_history.db"


def get_connection():
    """Создаёт подключение к базе данных."""

    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row

    return connection


def init_database():
    """Создаёт таблицу истории, если её ещё нет."""

    with get_connection() as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                problem TEXT NOT NULL,
                solution TEXT NOT NULL,
                report TEXT,
                math_result TEXT,
                math_error TEXT,
                created_at TEXT NOT NULL
            )
        """)

        connection.commit()


def save_solution(result: dict) -> int:
    """Сохраняет результат решения и возвращает его ID."""

    created_at = datetime.now().astimezone().isoformat(
        timespec="seconds"
    )

    with get_connection() as connection:
        cursor = connection.execute("""
            INSERT INTO history (
                problem,
                solution,
                report,
                math_result,
                math_error,
                created_at
            )
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            result["problem"],
            result["solution"],
            result["report"],
            str(result["math_result"])
            if result["math_result"] is not None else None,
            result["math_error"],
            created_at
        ))

        connection.commit()

        return cursor.lastrowid


def get_history():
    """Возвращает все сохранённые решения."""

    with get_connection() as connection:
        rows = connection.execute("""
            SELECT *
            FROM history
            ORDER BY id DESC
        """).fetchall()

        return [dict(row) for row in rows]


def get_solution(solution_id: int):
    """Возвращает одну запись истории по её ID."""

    with get_connection() as connection:
        row = connection.execute("""
            SELECT *
            FROM history
            WHERE id = ?
        """, (solution_id,)).fetchone()

        return dict(row) if row else None


def delete_solution(solution_id: int):
    """Удаляет одну запись истории."""

    with get_connection() as connection:
        connection.execute("""
            DELETE FROM history
            WHERE id = ?
        """, (solution_id,))

        connection.commit()


def clear_history():
    """Удаляет всю историю решений."""

    with get_connection() as connection:
        connection.execute("DELETE FROM history")
        connection.commit()
