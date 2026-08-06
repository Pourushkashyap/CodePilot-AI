from services.answer_cache_store import get_cached_answer
from state.state import CodePilotState


def answer_cache_lookup_agent(state: CodePilotState) -> CodePilotState:
    """
    Checks whether the current question already exists
    in the answer cache.
    """

    if state.get("error"):
        return state

    try:
        project_id = state.get("project_id")
        question = state.get("user_query")

        if not project_id or not question:
            raise ValueError("Missing project_id or user_query.")

        cached = get_cached_answer(project_id, question)

        # -------------------------
        # Cache HIT
        # -------------------------
        if cached:

            print("=" * 60)
            print("Answer Cache")
            print("Status : HIT")
            print("=" * 60)

            return {
                **state,
                "cache_hit": True,
                "final_answer": cached["answer"],
                "sources": cached["sources"],
                "error": None,
            }

        # -------------------------
        # Cache MISS
        # -------------------------
        print("=" * 60)
        print("Answer Cache")
        print("Status : MISS")
        print("=" * 60)

        return {
            **state,
            "cache_hit": False,
            "error": None,
        }

    except Exception as e:

        return {
            **state,
            "cache_hit": False,
            "error": str(e),
        }