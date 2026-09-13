from services.retriever import retrieve_top_chunks
from state.state import CodePilotState

from langsmith import traceable


INITIAL_TOP_K = 5
# EXPANDED_TOP_K = 15


@traceable(name="retriever_agent")
def retriever_agent(state: CodePilotState) -> CodePilotState:

    if state.get("error"):
        return state

    try:

        user_query = state.get("user_query")
        project_id = state.get("project_id")

        if not user_query or not project_id:
            raise ValueError("Missing user_query or project_id.")

        results = retrieve_top_chunks(
            user_query,
            project_id,
            top_k=INITIAL_TOP_K,
        )

        retrieved_chunks = [
            {
                "relative_path": c.relative_path,
                "chunk_type": c.chunk_type,
                "name": c.name,
                "text": c.text,
                "line_start": c.line_start,
                "line_end": c.line_end,
                "score": float(score),
            }
            for c, score in results
        ]

        max_score = max(
            (chunk["score"] for chunk in retrieved_chunks),
            default=0.0,
        )

        print("=" * 70)
        print("Retriever Agent")
        print("Initial retrieval")
        print("Query :", user_query)
        print("Chunks:", len(retrieved_chunks))
        print("Max score:", round(max_score, 4))
        print("=" * 70)

        return {
            **state,
            "retrieved_chunks": retrieved_chunks,
            "retrieval_done": True,
            "retrieval_attempts": 1,
            "retrieval_max_score": max_score,
            "error": None,
        }

    except Exception as e:

        return {
            **state,
            "retrieval_done": False,
            "retrieval_attempts": 0,
            "retrieval_max_score": 0.0,
            "error": str(e),
        }