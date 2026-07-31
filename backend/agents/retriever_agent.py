# agents/retriever_agent.py
from config import DATABASE_PATH
from services.retriever import retrieve_top_chunks
from state.state import CodePilotState


def retriever_agent(state: CodePilotState) -> CodePilotState:
    if state.get("error"):
        return state

    try:
        user_query = state.get("user_query")
        project_id = state.get("project_id")

        if not user_query:
            raise ValueError("No user_query found in state.")

        if not project_id:
            raise ValueError("No project_id found in state.")

        results = retrieve_top_chunks(user_query, DATABASE_PATH, project_id, top_k=5)

        retrieved_chunks = [
            {
                "relative_path": chunk.relative_path,
                "chunk_type": chunk.chunk_type,
                "name": chunk.name,
                "text": chunk.text,
                "line_start": chunk.line_start,
                "line_end": chunk.line_end,
                "score": score,
            }
            for chunk, score in results
        ]

        return {
            **state,
            "retrieved_chunks": retrieved_chunks,
            "retrieval_done": True,
            "error": None,
        }

    except Exception as e:
        return {
            **state,
            "retrieval_done": False,
            "error": str(e),
        }