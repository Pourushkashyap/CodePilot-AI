# services/project_store.py
import json
import sqlite3
from pathlib import Path


def save_project(
    db_path: Path,
    project_id: str,
    user_id: str,
    project_name: str,
    project_type: str,
    repository_path: str,
    source: str,
    languages: list[str],
    frameworks: list[str],
    total_files: int,
    total_folders: int,
) -> None:
    with sqlite3.connect(db_path) as conn:
        conn.execute(
            """
            INSERT OR REPLACE INTO projects
            (project_id, user_id, project_name, project_type, repository_path, source, languages, frameworks, total_files, total_folders)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (project_id, user_id, project_name, project_type, repository_path, source,
             json.dumps(languages), json.dumps(frameworks), total_files, total_folders),
        )
        conn.commit()


def load_project(db_path: Path, project_id: str, user_id: str) -> dict | None:
    """
    user_id is required here too — prevents User A from loading User B's
    project just by guessing/knowing a project_id.
    """
    with sqlite3.connect(db_path) as conn:
        cursor = conn.execute(
            """
            SELECT project_id, project_name, project_type, repository_path, source,
                   languages, frameworks, total_files, total_folders
            FROM projects WHERE project_id = ? AND user_id = ?
            """,
            (project_id, user_id),
        )
        row = cursor.fetchone()

    if row is None:
        return None

    return {
        "project_id": row[0], "project_name": row[1], "project_type": row[2],
        "repository_path": row[3], "source": row[4],
        "languages": json.loads(row[5]), "frameworks": json.loads(row[6]),
        "total_files": row[7], "total_folders": row[8],
    }


def find_project_by_source(db_path: Path, user_id: str, source: str) -> str | None:
    with sqlite3.connect(db_path) as conn:
        cursor = conn.execute(
            "SELECT project_id FROM projects WHERE user_id = ? AND source = ?",
            (user_id, source),
        )
        row = cursor.fetchone()

    return row[0] if row else None


def list_projects(db_path: Path, user_id: str) -> list[dict]:
    with sqlite3.connect(db_path) as conn:
        cursor = conn.execute(
            "SELECT project_id, project_name, project_type, created_at FROM projects WHERE user_id = ? ORDER BY created_at DESC",
            (user_id,),
        )
        rows = cursor.fetchall()

    return [
        {"project_id": row[0], "project_name": row[1], "project_type": row[2], "created_at": row[3]}
        for row in rows
    ]