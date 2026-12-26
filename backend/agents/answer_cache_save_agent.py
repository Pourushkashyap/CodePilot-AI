from services.answer_cache_store import save_cached_answer
from services.source_metadata import sources_for_cache_save
from state.state import CodePilotState


def answer_cache_save_agent(state: CodePilotState) -> CodePilotState:
    """
    Save validated answers into the cache.

    Only answers that pass the Output Guardrail
    should be cached.
    """

    if state.get("error"):
        return state

    try:
        # Don't cache blocked answers
        if not state.get("output_allowed", False):
            return state

        project_id = state.get("project_id")
        question = state.get("user_query")
        answer = state.get("final_answer")
        sources = sources_for_cache_save(state)

        if not project_id or not question or not answer:
            raise ValueError(
                "Missing project_id, user_query, or final_answer."
            )

        save_cached_answer(
            project_id=project_id,
            question=question,
            answer=answer,
            sources=sources,
        )

        print("=" * 60)
        print("Answer Cache")
        print("Status : SAVED")
        print("=" * 60)

        return {
            **state,
            "cache_saved": True,
            "error": None,
        }

    except Exception as e:

        print("Answer Cache Save Error:", str(e))

        return {
            **state,
            "cache_saved": False,
            "error": str(e),
        }
