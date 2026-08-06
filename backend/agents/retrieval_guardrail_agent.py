from services.retrieval_guardrail import evaluate_retrieval
from state.state import CodePilotState


CONFIDENCE_THRESHOLD = 0.70


def retrieval_guardrail_agent(state: CodePilotState) -> CodePilotState:

    if state.get("error"):
        return state

    try:

        question = state.get("user_query")
        retrieved_chunks = state.get("retrieved_chunks", [])

        result = evaluate_retrieval(
            question=question,
            retrieved_chunks=retrieved_chunks,
        )

        decision = result["decision"]
        confidence = result["confidence"]
        reason = result["reason"]

        print("=" * 60)
        print("Retrieval Guardrail")
        print("Decision   :", decision)
        print("Confidence :", confidence)
        print("Reason     :", reason)
        print("=" * 60)

        sufficient = (
            decision == "SUFFICIENT"
            and confidence >= CONFIDENCE_THRESHOLD
        )

        if not sufficient:

            return {
                **state,
                "retrieval_sufficient": False,
                "retrieval_confidence": confidence,
                "retrieval_reason": reason,
                "final_answer": (
                    "I couldn't find enough relevant implementation in the indexed repository "
                    "to answer this question confidently.\n\n"
                    f"Reason: {reason}\n\n"
                    "If you intended to ask about this project's implementation, "
                    "try mentioning the file name, class, function, or module.\n\n"
                    "If you're asking about a general programming concept "
                    "(for example JWT, OAuth, Docker, FastAPI, PostgreSQL, etc.), "
                    "ask it as a general programming question."
                ),
                "error": None,
            }

        return {
            **state,
            "retrieval_sufficient": True,
            "retrieval_confidence": confidence,
            "retrieval_reason": reason,
            "error": None,
        }

    except Exception as e:

        return {
            **state,
            "retrieval_sufficient": False,
            "retrieval_confidence": 0.0,
            "retrieval_reason": str(e),
            "final_answer": (
                "Unable to validate retrieved context."
            ),
            "error": None,
        }