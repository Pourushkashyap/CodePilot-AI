# agents/retriever_agent.py
from services.retriever import retrieve_top_chunks
from state.state import CodePilotState

from langsmith import traceable
@traceable(name="retriever_agent")
def retriever_agent(state: CodePilotState) -> CodePilotState:
    if state.get("error"):
        return state
    try:
        user_query = state.get("user_query")
        project_id = state.get("project_id")
        if not user_query or not project_id:
            raise ValueError("Missing user_query or project_id.")
        results = retrieve_top_chunks(user_query, project_id, top_k=5)
        retrieved_chunks = [
            {"relative_path": c.relative_path, "chunk_type": c.chunk_type, "name": c.name,
             "text": c.text, "line_start": c.line_start, "line_end": c.line_end, "score": s}
            for c, s in results
        ]
        return {**state, "retrieved_chunks": retrieved_chunks, "retrieval_done": True, "error": None}
    except Exception as e:
        return {**state, "retrieval_done": False, "error": str(e)}