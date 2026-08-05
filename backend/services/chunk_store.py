from models.chunk_metadata import CodeChunk
from services.db import get_connection

EMBEDDING_DIMENSIONS = 3072


def _to_pgvector_literal(embedding: list[float]) -> str:
    return "[" + ",".join(str(x) for x in embedding) + "]"


def _parse_pgvector(raw) -> list[float]:
    if isinstance(raw, list):
        return raw
    return [float(x) for x in raw.strip("[]").split(",")]


def init_chunks_table():
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("CREATE EXTENSION IF NOT EXISTS vector")
            cur.execute(f"""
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
                    embedding VECTOR({EMBEDDING_DIMENSIONS})
                )
            """)
            cur.execute("CREATE INDEX IF NOT EXISTS idx_chunks_project_id ON chunks(project_id)")
            cur.execute(f"""
                CREATE INDEX IF NOT EXISTS idx_chunks_embedding
                ON chunks USING hnsw ((embedding::halfvec({EMBEDDING_DIMENSIONS})) halfvec_cosine_ops)
            """)


def save_chunks(chunks: list[CodeChunk]) -> None:
    if not chunks:
        return
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM chunks WHERE project_id = %s", (chunks[0].project_id,))
            for c in chunks:
                cur.execute(
                    """
                    INSERT INTO chunks
                    (chunk_id, project_id, file_id, relative_path, language, chunk_type, name, text, line_start, line_end, embedding)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s::vector)
                    ON CONFLICT (chunk_id) DO UPDATE SET text = EXCLUDED.text, embedding = EXCLUDED.embedding
                    """,
                    (c.chunk_id, c.project_id, c.file_id, c.relative_path, c.language, c.chunk_type,
                     c.name, c.text, c.line_start, c.line_end, _to_pgvector_literal(c.embedding)),
                )


def load_chunks_by_project(project_id: str) -> list[CodeChunk]:
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT chunk_id, project_id, file_id, relative_path, language, chunk_type,
                       name, text, line_start, line_end, embedding
                FROM chunks WHERE project_id = %s
                """,
                (project_id,),
            )
            rows = cur.fetchall()
    return [
        CodeChunk(chunk_id=r[0], project_id=r[1], file_id=r[2], relative_path=r[3],
                  language=r[4], chunk_type=r[5], name=r[6], text=r[7],
                  line_start=r[8], line_end=r[9], embedding=_parse_pgvector(r[10]))
        for r in rows
    ]


def search_similar_chunks(project_id: str, query_embedding: list[float], top_k: int = 5) -> list[tuple[CodeChunk, float]]:
    query_literal = _to_pgvector_literal(query_embedding)
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                f"""
                SELECT chunk_id, project_id, file_id, relative_path, language, chunk_type,
                       name, text, line_start, line_end, embedding,
                       1 - (embedding::halfvec({EMBEDDING_DIMENSIONS}) <=> %s::halfvec({EMBEDDING_DIMENSIONS})) AS similarity
                FROM chunks
                WHERE project_id = %s
                ORDER BY embedding::halfvec({EMBEDDING_DIMENSIONS}) <=> %s::halfvec({EMBEDDING_DIMENSIONS})
                LIMIT %s
                """,
                (query_literal, project_id, query_literal, top_k),
            )
            rows = cur.fetchall()

    results = []
    for r in rows:
        chunk = CodeChunk(chunk_id=r[0], project_id=r[1], file_id=r[2], relative_path=r[3],
                           language=r[4], chunk_type=r[5], name=r[6], text=r[7],
                           line_start=r[8], line_end=r[9], embedding=_parse_pgvector(r[10]))
        results.append((chunk, r[11]))
    return results