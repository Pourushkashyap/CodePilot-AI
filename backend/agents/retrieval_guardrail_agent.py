from services.retrieval_guardrail import evaluate_retrieval
from state.state import CodePilotState


CONFIDENCE_THRESHOLD = 0.70
MAX_RETRIEVAL_ATTEMPTS = 2


def _build_retrieval_failure_message(
    status: str,
    reason: str,
) -> str:
    """
    Build the user-facing response when retrieval is still
    insufficient after the allowed retrieval attempts.
    """

    if status == "NOT_FOUND":
        return (
            "I couldn't find an implementation for this functionality "
            "in the indexed repository.\n\n"
            f"Reason: {reason}\n\n"
            "This does not necessarily mean the feature does not exist. "
            "It means that the indexed repository context did not provide "
            "enough evidence to answer the question confidently."
        )

    return (
        "I couldn't retrieve enough relevant implementation to answer "
        "this confidently.\n\n"
        f"Reason: {reason}\n\n"
        "The relevant code may exist in the repository but was not "
        "strongly identified by retrieval. Try mentioning the file, "
        "function, class, or module if you know it."
    )


def retrieval_guardrail_agent(
    state: CodePilotState,
) -> CodePilotState:
    """
    Evaluate whether the retrieved repository context is sufficient.

    Retrieval flow:

        Attempt 1
            |
            +-- SUFFICIENT --> Continue to context builder
            |
            +-- insufficient --> Expanded retrieval
                                      |
                                  Attempt 2
                                      |
                                      +-- SUFFICIENT --> Continue
                                      |
                                      +-- insufficient --> Stop

    The graph decides whether to perform the expanded retrieval.
    This agent only evaluates the current retrieval result.
    """

    # If another agent already produced an error, don't continue.
    if state.get("error"):
        return state

    try:
        question = state.get("user_query", "").strip()
        retrieved_chunks = state.get("retrieved_chunks", [])

        if not question:
            raise ValueError(
                "Missing user_query in retrieval guardrail."
            )

        # Number of retrieval attempts already performed.
        attempts = state.get("retrieval_attempts", 1)

        # ---------------------------------------------------------
        # Evaluate retrieval
        # ---------------------------------------------------------

        result = evaluate_retrieval(
            question=question,
            retrieved_chunks=retrieved_chunks,
        )

        decision = str(
            result.get("decision", "POSSIBLY_MISSED")
        ).upper()

        confidence = float(
            result.get("confidence", 0.0)
        )

        reason = result.get(
            "reason",
            "No retrieval evaluation reason was provided.",
        )

        # Protect against unexpected LLM output.
        if decision not in {
            "SUFFICIENT",
            "POSSIBLY_MISSED",
            "NOT_FOUND",
        }:
            decision = "POSSIBLY_MISSED"

        # ---------------------------------------------------------
        # Logging
        # ---------------------------------------------------------

        print("=" * 70)
        print("Retrieval Guardrail")
        print("Attempt    :", attempts)
        print("Chunks     :", len(retrieved_chunks))
        print("Decision   :", decision)
        print("Confidence :", confidence)
        print("Reason     :", reason)
        print("=" * 70)

        # ---------------------------------------------------------
        # Case 1: Retrieval is sufficient
        # ---------------------------------------------------------

        sufficient = (
            decision == "SUFFICIENT"
            and confidence >= CONFIDENCE_THRESHOLD
        )

        if sufficient:
            return {
                **state,

                "retrieval_sufficient": True,
                "retrieval_status": "SUFFICIENT",
                "retrieval_confidence": confidence,
                "retrieval_reason": reason,

                "error": None,
            }

        # ---------------------------------------------------------
        # Case 2: Retrieval is insufficient but we can retry
        # ---------------------------------------------------------

        if attempts < MAX_RETRIEVAL_ATTEMPTS:

            print(
                f"Retrieval insufficient. "
                f"Allowing expanded retrieval "
                f"(attempt {attempts + 1})."
            )

            return {
                **state,

                "retrieval_sufficient": False,
                "retrieval_status": decision,
                "retrieval_confidence": confidence,
                "retrieval_reason": reason,

                "error": None,
            }

        # ---------------------------------------------------------
        # Case 3: Maximum attempts reached
        # ---------------------------------------------------------

        final_message = _build_retrieval_failure_message(
            status=decision,
            reason=reason,
        )

        print(
            "Maximum retrieval attempts reached. "
            "Returning retrieval failure response."
        )

        return {
            **state,

            "retrieval_sufficient": False,
            "retrieval_status": decision,
            "retrieval_confidence": confidence,
            "retrieval_reason": reason,

            "final_answer": final_message,

            "error": None,
        }

    except Exception as e:

        print("=" * 70)
        print("Retrieval Guardrail Error")
        print(str(e))
        print("=" * 70)

        return {
            **state,

            "retrieval_sufficient": False,
            "retrieval_status": "POSSIBLY_MISSED",
            "retrieval_confidence": 0.0,
            "retrieval_reason": str(e),

            "final_answer": (
                "I couldn't evaluate the retrieved repository context "
                "reliably enough to answer this question."
            ),

            "error": None,
        }