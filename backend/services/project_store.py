import json
from services.db import get_connection


def init_projects_table():
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("""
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
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    UNIQUE (user_id, source)
                )
            """)
            cur.execute("CREATE INDEX IF NOT EXISTS idx_projects_user_id ON projects(user_id)")


def save_project(project_id, user_id, project_name, project_type, repository_path, source,
                  languages, frameworks, total_files, total_folders):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO projects
                (project_id, user_id, project_name, project_type, repository_path, source, languages, frameworks, total_files, total_folders)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                ON CONFLICT (project_id) DO UPDATE SET
                    project_name = EXCLUDED.project_name, project_type = EXCLUDED.project_type,
                    repository_path = EXCLUDED.repository_path, languages = EXCLUDED.languages,
                    frameworks = EXCLUDED.frameworks, total_files = EXCLUDED.total_files,
                    total_folders = EXCLUDED.total_folders
                """,
                (project_id, user_id, project_name, project_type, repository_path, source,
                 json.dumps(languages), json.dumps(frameworks), total_files, total_folders),
            )


def load_project(project_id: str, user_id: str) -> dict | None:
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT project_id, project_name, project_type, repository_path, source,
                       languages, frameworks, total_files, total_folders
                FROM projects WHERE project_id = %s AND user_id = %s
                """,
                (project_id, user_id),
            )
            row = cur.fetchone()
    if row is None:
        return None
    return {
        "project_id": row[0], "project_name": row[1], "project_type": row[2],
        "repository_path": row[3], "source": row[4],
        "languages": json.loads(row[5]), "frameworks": json.loads(row[6]),
        "total_files": row[7], "total_folders": row[8],
    }


def find_project_by_source(user_id: str, source: str) -> str | None:
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT project_id FROM projects WHERE user_id = %s AND source = %s", (user_id, source))
            row = cur.fetchone()
    return row[0] if row else None


def list_projects(user_id: str) -> list[dict]:
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT project_id, project_name, project_type, source, created_at FROM projects WHERE user_id = %s ORDER BY created_at DESC",
                (user_id,),
            )
            rows = cur.fetchall()
    return [{"project_id": r[0], "project_name": r[1], "project_type": r[2], "source": r[3], "created_at": str(r[4])} for r in rows]