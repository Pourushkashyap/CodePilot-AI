import json
from models.dependency_metadata import DependencyEdge
from services.db import get_connection


def init_dependencies_table():
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                CREATE TABLE IF NOT EXISTS dependencies (
                    dependency_id SERIAL PRIMARY KEY,
                    project_id TEXT NOT NULL,
                    source_file TEXT NOT NULL,
                    target_file TEXT NOT NULL,
                    imported_names TEXT
                )
            """)
            cur.execute("CREATE INDEX IF NOT EXISTS idx_dep_project ON dependencies(project_id)")
            cur.execute("CREATE INDEX IF NOT EXISTS idx_dep_target ON dependencies(project_id, target_file)")
            cur.execute("CREATE INDEX IF NOT EXISTS idx_dep_source ON dependencies(project_id, source_file)")


def save_dependencies(project_id: str, edges: list[DependencyEdge]) -> None:
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM dependencies WHERE project_id = %s", (project_id,))
            for e in edges:
                cur.execute(
                    "INSERT INTO dependencies (project_id, source_file, target_file, imported_names) VALUES (%s, %s, %s, %s)",
                    (project_id, e.source_file, e.target_file, json.dumps(e.imported_names)),
                )


def get_dependents(project_id: str, target_file: str) -> list[dict]:
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT source_file, imported_names FROM dependencies WHERE project_id = %s AND target_file = %s", (project_id, target_file))
            rows = cur.fetchall()
    return [{"file": r[0], "imported_names": json.loads(r[1])} for r in rows]


def get_dependencies_of(project_id: str, source_file: str) -> list[dict]:
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT target_file, imported_names FROM dependencies WHERE project_id = %s AND source_file = %s", (project_id, source_file))
            rows = cur.fetchall()
    return [{"file": r[0], "imported_names": json.loads(r[1])} for r in rows]


def get_all_edges(project_id: str) -> list[tuple[str, str]]:
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT source_file, target_file FROM dependencies WHERE project_id = %s", (project_id,))
            return cur.fetchall()


def find_circular_dependencies(project_id: str) -> list[list[str]]:
    edges = get_all_edges(project_id)
    graph: dict[str, list[str]] = {}
    for source, target in edges:
        graph.setdefault(source, []).append(target)

    cycles, visited, in_stack, path = [], set(), set(), []

    def dfs(node: str):
        if node in in_stack:
            cycles.append(path[path.index(node):] + [node])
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


def find_file_by_partial_name(project_id: str, name_hint: str) -> str | None:
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT DISTINCT relative_path FROM chunks WHERE project_id = %s AND (name = %s OR relative_path LIKE %s) LIMIT 1",
                (project_id, name_hint, f"%{name_hint}%"),
            )
            row = cur.fetchone()
    return row[0] if row else None