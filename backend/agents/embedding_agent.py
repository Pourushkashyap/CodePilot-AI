# agents/embedding_agent.py
from services.chunk_builder import build_chunks
from services.embedding_gateway import embedding_gateway
from services.chunk_store import save_chunks
from state.state import CodePilotState


def embedding_agent(state: CodePilotState) -> CodePilotState:
    if state.get("error"):
        return state
    try:
        parsed_files = state.get("parsed_files")
        project_id = state.get("project_id")
        if not parsed_files or not project_id:
            raise ValueError("Missing parsed_files or project_id.")
        chunks = build_chunks(parsed_files, project_id)
        texts = [c.text for c in chunks]
        embeddings = embedding_gateway.embed(texts)
        for c, e in zip(chunks, embeddings):
            c.embedding = e
        save_chunks(chunks)
        return {**state, "chunks": chunks, "total_chunks": len(chunks), "repository_embedded": True, "error": None}
    except Exception as e:
        return {**state, "repository_embedded": False, "error": str(e)}