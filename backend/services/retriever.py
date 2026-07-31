from pathlib import Path

from models.chunk_metadata import CodeChunk
from services.chunk_store import load_chunks_by_project
from services.embedding_client import embed_texts
from services.similarity import cosine_similarity


def retrieve_top_chunks(
    query: str,
    db_path: Path,
    project_id: str,
    top_k: int = 5,
) -> list[tuple[CodeChunk, float]]:
    query_embedding = embed_texts([query])[0]

    project_chunks = load_chunks_by_project(db_path, project_id)

    if not project_chunks:
        return []

    scored_chunks = [
        (chunk, cosine_similarity(query_embedding, chunk.embedding))
        for chunk in project_chunks
    ]

    scored_chunks.sort(key=lambda pair: pair[1], reverse=True)

    return scored_chunks[:top_k]