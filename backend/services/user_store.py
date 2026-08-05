import uuid
from services.db import get_connection


def init_users_table():
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    user_id TEXT PRIMARY KEY,
                    email TEXT NOT NULL UNIQUE,
                    hashed_password TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)


def create_user(email: str, hashed_password: str) -> str:
    user_id = str(uuid.uuid4())
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO users (user_id, email, hashed_password) VALUES (%s, %s, %s)",
                (user_id, email, hashed_password),
            )
    return user_id


def get_user_by_email(email: str) -> dict | None:
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT user_id, email, hashed_password FROM users WHERE email = %s", (email,))
            row = cur.fetchone()
    if row is None:
        return None
    return {"user_id": row[0], "email": row[1], "hashed_password": row[2]}


def get_user_by_id(user_id: str) -> dict | None:
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT user_id, email FROM users WHERE user_id = %s", (user_id,))
            row = cur.fetchone()
    if row is None:
        return None
    return {"user_id": row[0], "email": row[1]}