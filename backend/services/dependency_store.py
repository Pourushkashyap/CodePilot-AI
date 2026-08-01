# services/dependency_store.py
import json
import sqlite3
from pathlib import Path

from models.dependency_metadata import DependencyEdge


def init_dependencies_table(db_path: Path) -> None:
    with sqlite3.connect(db_path) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS dependencies (
                dependency_id INTEGER PRIMARY KEY AUTOINCREMENT,
                project_id TEXT NOT NULL,
                source_file TEXT NOT NULL,
                target_file TEXT NOT NULL,
                imported_names TEXT
            )
        """)
        conn.execute("CREATE INDEX IF NOT EXISTS idx_dep_project ON dependencies(project_id)")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_dep_target ON dependencies(project_id, target_file)")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_dep_source ON dependencies(project_id, source_file)")
        conn.commit()


def save_dependencies(db_path: Path, project_id: str, edges: list[DependencyEdge]) -> None:
    with sqlite3.connect(db_path) as conn:
        conn.execute("DELETE FROM dependencies WHERE project_id = ?", (project_id,))
        conn.executemany(
            """
            INSERT INTO dependencies (project_id, source_file, target_file, imported_names)
            VALUES (?, ?, ?, ?)
            """,
            [(project_id, e.source_file, e.target_file, json.dumps(e.imported_names)) for e in edges],
        )
        conn.commit()


def get_dependents(db_path: Path, project_id: str, target_file: str) -> list[dict]:
    """Files that import target_file — i.e. would be affected if it changes."""
    with sqlite3.connect(db_path) as conn:
        cursor = conn.execute(
            "SELECT source_file, imported_names FROM dependencies WHERE project_id = ? AND target_file = ?",
            (project_id, target_file),
        )
        rows = cursor.fetchall()

    return [{"file": row[0], "imported_names": json.loads(row[1])} for row in rows]


def get_dependencies_of(db_path: Path, project_id: str, source_file: str) -> list[dict]:
    """What does source_file itself import (within the project)?"""
    with sqlite3.connect(db_path) as conn:
        cursor = conn.execute(
            "SELECT target_file, imported_names FROM dependencies WHERE project_id = ? AND source_file = ?",
            (project_id, source_file),
        )
        rows = cursor.fetchall()

    return [{"file": row[0], "imported_names": json.loads(row[1])} for row in rows]


def get_all_edges(db_path: Path, project_id: str) -> list[tuple[str, str]]:
    with sqlite3.connect(db_path) as conn:
        cursor = conn.execute(
            "SELECT source_file, target_file FROM dependencies WHERE project_id = ?",
            (project_id,),
        )
        return cursor.fetchall()


def find_circular_dependencies(db_path: Path, project_id: str) -> list[list[str]]:
    """
    Detects cycles in the file-import graph using DFS.
    Returns a list of cycles, each cycle being a list of file paths in order.
    """
    edges = get_all_edges(db_path, project_id)

    graph: dict[str, list[str]] = {}
    for source, target in edges:
        graph.setdefault(source, []).append(target)

    cycles = []
    visited = set()
    in_stack = set()
    path: list[str] = []

    def dfs(node: str):
        if node in in_stack:
            cycle_start = path.index(node)
            cycles.append(path[cycle_start:] + [node])
            return
        if node in visited:
            return

        visited.add(node)
        in_stack.add(node)
        path.append(node)

        for neighbor in graph.get(node, []):
            dfs(neighbor)

        path.pop()
        in_stack.discard(node)

    for node in list(graph.keys()):
        if node not in visited:
            dfs(node)

    return cycles


def find_file_by_partial_name(db_path: Path, project_id: str, name_hint: str) -> str | None:
    with sqlite3.connect(db_path) as conn:
        cursor = conn.execute(
            """
            SELECT DISTINCT relative_path FROM chunks
            WHERE project_id = ? AND (name = ? OR relative_path LIKE ?)
            LIMIT 1
            """,
            (project_id, name_hint, f"%{name_hint}%"),
        )
        row = cursor.fetchone()

    return row[0] if row else None