import json
import re
import uuid

from services.db import get_connection


def init_answer_cache_table():
    with get_connection() as conn:
        with conn.cursor() as cur:

            cur.execute("""
                CREATE TABLE IF NOT EXISTS answer_cache (

                    cache_id TEXT PRIMARY KEY,

                    project_id TEXT NOT NULL,

                    normalized_question TEXT NOT NULL,

                    answer TEXT NOT NULL,

                    sources TEXT,

                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)

            cur.execute("""
                CREATE INDEX IF NOT EXISTS idx_answer_cache
                ON answer_cache(project_id, normalized_question)
            """)


def normalize_question(question: str) -> str:

    question = question.lower().strip()

    question = re.sub(r"\s+", " ", question)

    question = re.sub(r"[^\w\s]", "", question)

    return question


def get_cached_answer(project_id: str, question: str):

    normalized = normalize_question(question)

    with get_connection() as conn:
        with conn.cursor() as cur:

            cur.execute(
                """
                SELECT answer, sources
                FROM answer_cache
                WHERE project_id=%s
                AND normalized_question=%s
                LIMIT 1
                """,
                (project_id, normalized),
            )

            row = cur.fetchone()

    if row is None:
        return None

    return {
        "answer": row[0],
        "sources": json.loads(row[1]) if row[1] else [],
    }


def save_cached_answer(
    project_id: str,
    question: str,
    answer: str,
    sources: list,
):

    normalized = normalize_question(question)

    with get_connection() as conn:
        with conn.cursor() as cur:

            cur.execute(
                """
                INSERT INTO answer_cache
                (
                    cache_id,
                    project_id,
                    normalized_question,
                    answer,
                    sources
                )
                VALUES (%s,%s,%s,%s,%s)
                """,
                (
                    str(uuid.uuid4()),
                    project_id,
                    normalized,
                    answer,
                    json.dumps(sources),
                ),
            )