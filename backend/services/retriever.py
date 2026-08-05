from services.chunk_store import search_similar_chunks
from services.embedding_client import embed_texts


def retrieve_top_chunks(query: str, project_id: str, top_k: int = 5):
    query_embedding = embed_texts([query])[0]
    return search_similar_chunks(project_id, query_embedding, top_k)