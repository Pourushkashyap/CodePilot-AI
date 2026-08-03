# services/chunk_store.py — only the projects table definition changes
import json
import sqlite3
from pathlib import Path

from models.chunk_metadata import CodeChunk


def init_db(db_path: Path) -> None:
    db_path.parent.mkdir(parents=True, exist_ok=True)

    with sqlite3.connect(db_path) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS chunks (
                chunk_id TEXT PRIMARY KEY,
                project_id TEXT NOT NULL,
                file_id TEXT NOT NULL,
                relative_path TEXT NOT NULL,
                language TEXT NOT NULL,
                chunk_type TEXT NOT NULL,
                name TEXT NOT NULL,
                text TEXT NOT NULL,
                line_start INTEGER,
                line_end INTEGER,
                embedding TEXT NOT NULL
            )
        """)
        conn.execute("CREATE INDEX IF NOT EXISTS idx_chunks_project_id ON chunks(project_id)")

        conn.execute("""
            CREATE TABLE IF NOT EXISTS projects (
                project_id TEXT PRIMARY KEY,
                user_id TEXT NOT NULL,
                project_name TEXT NOT NULL,
                project_type TEXT NOT NULL,
                repository_path TEXT NOT NULL,
                source TEXT NOT NULL,
                languages TEXT NOT NULL,
                frameworks TEXT NOT NULL,
                total_files INTEGER,
                total_folders INTEGER,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)
        conn.execute("CREATE UNIQUE INDEX IF NOT EXISTS idx_projects_source ON projects(source)")

        conn.execute("""
            CREATE TABLE IF NOT EXISTS chat_messages (
                message_id TEXT PRIMARY KEY,
                project_id TEXT NOT NULL,
                role TEXT NOT NULL,
                content TEXT NOT NULL,
                intent TEXT,
                sources TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)
        conn.execute("CREATE INDEX IF NOT EXISTS idx_chat_project_id ON chat_messages(project_id)")

        conn.commit()


def save_chunks(db_path: Path, chunks: list[CodeChunk]) -> None:
    with sqlite3.connect(db_path) as conn:
        conn.executemany(
            """
            INSERT OR REPLACE INTO chunks
            (chunk_id, project_id, file_id, relative_path, language, chunk_type, name, text, line_start, line_end, embedding)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            [
                (c.chunk_id, c.project_id, c.file_id, c.relative_path, c.language, c.chunk_type,
                 c.name, c.text, c.line_start, c.line_end, json.dumps(c.embedding))
                for c in chunks
            ],
        )
        conn.commit()


def load_chunks_by_project(db_path: Path, project_id: str) -> list[CodeChunk]:
    with sqlite3.connect(db_path) as conn:
        cursor = conn.execute(
            """
            SELECT chunk_id, project_id, file_id, relative_path, language, chunk_type,
                   name, text, line_start, line_end, embedding
            FROM chunks WHERE project_id = ?
            """,
            (project_id,),
        )
        rows = cursor.fetchall()

    return [
        CodeChunk(
            chunk_id=row[0], project_id=row[1], file_id=row[2], relative_path=row[3],
            language=row[4], chunk_type=row[5], name=row[6], text=row[7],
            line_start=row[8], line_end=row[9], embedding=json.loads(row[10]),
        )
        for row in rows
    ]


def delete_chunks_by_project(db_path: Path, project_id: str) -> None:
    """Used when re-ingesting an existing project — clears old chunks before saving new ones."""
    with sqlite3.connect(db_path) as conn:
        conn.execute("DELETE FROM chunks WHERE project_id = ?", (project_id,))
        conn.commit()