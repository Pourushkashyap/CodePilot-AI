# services/user_store.py
import sqlite3
import uuid
from pathlib import Path


def init_users_table(db_path: Path) -> None:
    with sqlite3.connect(db_path) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS users (
                user_id TEXT PRIMARY KEY,
                email TEXT NOT NULL UNIQUE,
                hashed_password TEXT NOT NULL,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)
        conn.commit()


def create_user(db_path: Path, email: str, hashed_password: str) -> str:
    user_id = str(uuid.uuid4())

    with sqlite3.connect(db_path) as conn:
        conn.execute(
            "INSERT INTO users (user_id, email, hashed_password) VALUES (?, ?, ?)",
            (user_id, email, hashed_password),
        )
        conn.commit()

    return user_id


def get_user_by_email(db_path: Path, email: str) -> dict | None:
    with sqlite3.connect(db_path) as conn:
        cursor = conn.execute(
            "SELECT user_id, email, hashed_password FROM users WHERE email = ?",
            (email,),
        )
        row = cursor.fetchone()

    if row is None:
        return None

    return {"user_id": row[0], "email": row[1], "hashed_password": row[2]}


def get_user_by_id(db_path: Path, user_id: str) -> dict | None:
    with sqlite3.connect(db_path) as conn:
        cursor = conn.execute(
            "SELECT user_id, email FROM users WHERE user_id = ?",
            (user_id,),
        )
        row = cursor.fetchone()

    if row is None:
        return None

    return {"user_id": row[0], "email": row[1]}