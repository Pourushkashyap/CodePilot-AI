# services/chat_store.py
import json
import sqlite3
import uuid
from pathlib import Path


def save_message(
    db_path: Path,
    project_id: str,
    role: str,
    content: str,
    intent: str | None = None,
    sources: list[dict] | None = None,
) -> None:
    with sqlite3.connect(db_path) as conn:
        conn.execute(
            """
            INSERT INTO chat_messages (message_id, project_id, role, content, intent, sources)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (str(uuid.uuid4()), project_id, role, content, intent,
             json.dumps(sources) if sources is not None else None),
        )
        conn.commit()


def get_messages(db_path: Path, project_id: str) -> list[dict]:
    with sqlite3.connect(db_path) as conn:
        cursor = conn.execute(
            """
            SELECT message_id, role, content, intent, sources, created_at
            FROM chat_messages WHERE project_id = ? ORDER BY created_at ASC
            """,
            (project_id,),
        )
        rows = cursor.fetchall()

    return [
        {
            "message_id": row[0], "role": row[1], "content": row[2],
            "intent": row[3], "sources": json.loads(row[4]) if row[4] else None,
            "created_at": row[5],
        }
        for row in rows
    ]