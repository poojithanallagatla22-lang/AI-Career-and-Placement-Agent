"""SQLite storage: one JSON document per student (easy to swap for MongoDB)."""
import json
import sqlite3
from contextlib import closing
from datetime import datetime
from pathlib import Path

DB_PATH = Path(__file__).parent / "career.db"


def _connect():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("CREATE TABLE IF NOT EXISTS students (id INTEGER PRIMARY KEY AUTOINCREMENT, data TEXT)")
    return conn


def create_student(data: dict) -> dict:
    with closing(_connect()) as conn, conn:
        cur = conn.execute("INSERT INTO students (data) VALUES (?)", (json.dumps(data),))
        data["id"] = cur.lastrowid
        conn.execute("UPDATE students SET data=? WHERE id=?", (json.dumps(data), data["id"]))
    return data


def get_student(student_id: int):
    with closing(_connect()) as conn:
        row = conn.execute("SELECT data FROM students WHERE id=?", (student_id,)).fetchone()
    return json.loads(row[0]) if row else None


def save_student(student: dict) -> None:
    with closing(_connect()) as conn, conn:
        conn.execute("UPDATE students SET data=? WHERE id=?", (json.dumps(student), student["id"]))


def log(student: dict, action: str) -> None:
    """Audit log: every agent or user action is recorded."""
    student["log"].append({"time": datetime.now().strftime("%Y-%m-%d %H:%M"), "action": action})
