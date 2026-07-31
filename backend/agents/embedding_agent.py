# agents/embedding_agent.py
from config import DATABASE_PATH
from services.chunk_builder import build_chunks
from services.embedding_client import embed_texts
from services.chunk_store import init_db, save_chunks
from state.state import CodePilotState


def embedding_agent(state: CodePilotState) -> CodePilotState:
    if state.get("error"):
        return state

    try:
        parsed_files = state.get("parsed_files")
        project_id = state.get("project_id")

        if not parsed_files:
            raise ValueError("No parsed_files found — run Parser Agent first.")

        if not project_id:
            raise ValueError("No project_id found in state.")

        chunks = build_chunks(parsed_files, project_id)

        if not chunks:
            raise ValueError("No chunks were built from parsed files.")

        texts = [chunk.text for chunk in chunks]
        embeddings = embed_texts(texts)

        for chunk, embedding in zip(chunks, embeddings):
            chunk.embedding = embedding

        init_db(DATABASE_PATH)
        save_chunks(DATABASE_PATH, chunks)

        return {
            **state,
            "chunks": chunks,
            "total_chunks": len(chunks),
            "repository_embedded": True,
            "error": None,
        }

    except Exception as e:
        return {
            **state,
            "repository_embedded": False,
            "error": str(e),
        }