"""Register and login. Passwords are stored only as salted hashes."""
import hashlib
import hmac
import secrets
import sqlite3
from contextlib import closing

from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel

from . import database as db

router = APIRouter(prefix="/auth")


class Credentials(BaseModel):
    email: str
    password: str


def _connect():
    conn = sqlite3.connect(db.DB_PATH)
    conn.execute("CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, email TEXT UNIQUE, "
                 "salt BLOB, hash BLOB, token TEXT, student_id INTEGER)")
    return conn


def _hash(password: str, salt: bytes) -> bytes:
    return hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 200_000)


def _new_session(conn, user_id: int, student_id) -> dict:
    token = secrets.token_urlsafe(32)
    conn.execute("UPDATE users SET token=? WHERE id=?", (token, user_id))
    return {"token": token, "student_id": student_id}


@router.post("/register")
def register(body: Credentials):
    email = body.email.strip().lower()
    if "@" not in email or len(body.password) < 8:
        raise HTTPException(400, "Enter a valid email and a password of at least 8 characters")
    salt = secrets.token_bytes(16)
    try:
        with closing(_connect()) as conn, conn:
            cur = conn.execute("INSERT INTO users (email, salt, hash) VALUES (?, ?, ?)",
                               (email, salt, _hash(body.password, salt)))
            return _new_session(conn, cur.lastrowid, None)
    except sqlite3.IntegrityError:
        raise HTTPException(400, "This email is already registered. Log in instead")


@router.post("/login")
def login(body: Credentials):
    with closing(_connect()) as conn, conn:
        row = conn.execute("SELECT id, salt, hash, student_id FROM users WHERE email=?",
                           (body.email.strip().lower(),)).fetchone()
        if not row or not hmac.compare_digest(row[2], _hash(body.password, row[1])):
            raise HTTPException(401, "Wrong email or password")
        return _new_session(conn, row[0], row[3])


def current_user(request: Request):
    """Returns (user_id, student_id) for the token, or None."""
    token = request.headers.get("authorization", "").removeprefix("Bearer ")
    if not token:
        return None
    with closing(_connect()) as conn:
        return conn.execute("SELECT id, student_id FROM users WHERE token=?", (token,)).fetchone()


def link_student(user_id: int, student_id: int) -> None:
    with closing(_connect()) as conn, conn:
        conn.execute("UPDATE users SET student_id=? WHERE id=?", (student_id, user_id))
