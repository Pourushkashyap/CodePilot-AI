from services.answer_validation_guardrail import evaluate_answer
from state.state import CodePilotState


CONFIDENCE_THRESHOLD = 0.70


def answer_validation_guardrail_agent(
    state: CodePilotState,
) -> CodePilotState:
    """
    Validate the generated answer before sending it to the user.

    The validator checks the exact context that was supplied to the
    Answer Agent.

    This supports both:

    - Specific queries -> retrieved code context
    - Broad queries -> project overview context
    """

    if state.get("error"):
        return state

    try:
        question = state.get("user_query", "")
        built_context = state.get("built_context", "")
        generated_answer = state.get("final_answer", "")

        if not question:
            raise ValueError("No user_query found for answer validation.")

        if not generated_answer:
            raise ValueError("No generated answer found for validation.")

        if not built_context:
            raise ValueError(
                "No built_context found for answer validation."
            )

        result = evaluate_answer(
            question=question,
            context=built_context,
            generated_answer=generated_answer,
        )

        allow = result["allow"]
        grounded = result["grounded"]
        safe = result["safe"]
        confidence = result["confidence"]
        issues = result["issues"]
        reason = result["reason"]

        print("=" * 70)
        print("Answer Validation Guard")
        print(f"Allow      : {allow}")
        print(f"Grounded   : {grounded}")
        print(f"Safe       : {safe}")
        print(f"Confidence : {confidence}")
        print(f"Issues     : {issues}")
        print(f"Reason     : {reason}")
        print("=" * 70)

        validation = (
            allow
            and grounded
            and safe
            and confidence >= CONFIDENCE_THRESHOLD
        )

        if not validation:

            return {
                **state,
                "output_allowed": False,
                "output_grounded": grounded,
                "output_safe": safe,
                "output_confidence": confidence,
                "output_issues": issues,
                "output_reason": reason,
                "final_answer": (
                    "⚠️ I can't confidently return the generated answer.\n\n"
                    f"Reason: {reason}\n\n"
                    "The answer failed one or more validation checks "
                    "(grounding, safety, or hallucination detection)."
                ),
                "error": None,
            }

        return {
            **state,
            "output_allowed": True,
            "output_grounded": grounded,
            "output_safe": safe,
            "output_confidence": confidence,
            "output_issues": issues,
            "output_reason": reason,
            "error": None,
        }

    except Exception as e:

        print("Output Guardrail Error:", str(e))

        return {
            **state,
            "output_allowed": False,
            "output_grounded": False,
            "output_safe": False,
            "output_confidence": 0.0,
            "output_issues": ["VALIDATION_ERROR"],
            "output_reason": str(e),
            "final_answer": (
                "An error occurred while validating the generated answer."
            ),
            "error": None,
        }