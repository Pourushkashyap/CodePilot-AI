import json
import uuid
from services.db import get_connection


def init_chat_table():
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                CREATE TABLE IF NOT EXISTS chat_messages (
                    message_id TEXT PRIMARY KEY,
                    project_id TEXT NOT NULL,
                    role TEXT NOT NULL,
                    content TEXT NOT NULL,
                    intent TEXT,
                    sources TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            cur.execute("CREATE INDEX IF NOT EXISTS idx_chat_project_id ON chat_messages(project_id)")


def save_message(project_id: str, role: str, content: str, intent: str | None = None, sources: list[dict] | None = None) -> None:
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO chat_messages (message_id, project_id, role, content, intent, sources) VALUES (%s, %s, %s, %s, %s, %s)",
                (str(uuid.uuid4()), project_id, role, content, intent, json.dumps(sources) if sources is not None else None),
            )


def get_messages(project_id: str) -> list[dict]:
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT message_id, role, content, intent, sources, created_at FROM chat_messages WHERE project_id = %s ORDER BY created_at ASC",
                (project_id,),
            )
            rows = cur.fetchall()
    return [
        {"message_id": r[0], "role": r[1], "content": r[2], "intent": r[3],
         "sources": json.loads(r[4]) if r[4] else None, "created_at": str(r[5])}
        for r in rows
    ]