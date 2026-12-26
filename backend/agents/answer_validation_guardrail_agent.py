from services.answer_generator import generate_answer
from services.answer_validation_guardrail import (
    AnswerValidationUnavailable,
    evaluate_answer,
)
from state.state import CodePilotState


CONFIDENCE_THRESHOLD = 0.70
MAX_ANSWER_ATTEMPTS = 2


def _fallback(state: CodePilotState, *, reason: str, validator_available: bool):
    if validator_available:
        answer = (
            "I couldn't verify this answer against the indexed repository "
            "context after one revision. Try asking about a specific file, "
            "class, or function so I can retrieve more focused evidence."
        )
        issue = "ANSWER_NOT_VERIFIED"
    else:
        answer = (
            "The answer verification service couldn't complete its check, "
            "so I can't safely present the generated answer as verified. "
            "Please try again shortly."
        )
        issue = "VALIDATOR_UNAVAILABLE"

    return {
        **state,
        "output_allowed": False,
        "output_grounded": False,
        "output_safe": False,
        "output_confidence": 0.0,
        "output_issues": [issue],
        "output_reason": reason,
        "final_answer": answer,
        "error": None,
    }


def answer_validation_guardrail_agent(
    state: CodePilotState,
) -> CodePilotState:
    """Validate an answer and allow one context-bound regeneration if needed."""
    if state.get("error"):
        return state

    try:
        question = state.get("user_query", "")
        built_context = state.get("built_context", "")
        if not question:
            return _fallback(
                state,
                reason="No question was available for answer validation.",
                validator_available=True,
            )
        if not built_context:
            return _fallback(
                state,
                reason="No repository context was available for answer validation.",
                validator_available=True,
            )

        answer = state.get("final_answer", "")
        answer = answer if isinstance(answer, str) else ""
        feedback = None

        for attempt in range(MAX_ANSWER_ATTEMPTS):
            if answer.strip():
                try:
                    result = evaluate_answer(
                        question=question,
                        context=built_context,
                        generated_answer=answer,
                    )
                except AnswerValidationUnavailable as exc:
                    return _fallback(
                        state,
                        reason=str(exc),
                        validator_available=False,
                    )

                allow = result["allow"]
                grounded = result["grounded"]
                safe = result["safe"]
                confidence = result["confidence"]
                issues = result["issues"]
                reason = result["reason"]

                print("=" * 70)
                print("Answer Validation Guard")
                print(f"Attempt    : {attempt + 1}/{MAX_ANSWER_ATTEMPTS}")
                print(f"Allow      : {allow}")
                print(f"Grounded   : {grounded}")
                print(f"Safe       : {safe}")
                print(f"Confidence : {confidence}")
                print(f"Issues     : {issues}")
                print(f"Reason     : {reason}")
                print("=" * 70)

                if allow and grounded and safe and confidence >= CONFIDENCE_THRESHOLD:
                    return {
                        **state,
                        "final_answer": answer,
                        "output_allowed": True,
                        "output_grounded": grounded,
                        "output_safe": safe,
                        "output_confidence": confidence,
                        "output_issues": issues,
                        "output_reason": reason,
                        "error": None,
                    }

                feedback = reason or "The answer did not pass validation."
                if confidence < CONFIDENCE_THRESHOLD:
                    feedback += (
                        f" Validator confidence {confidence:.2f} was below the "
                        f"required {CONFIDENCE_THRESHOLD:.2f} threshold."
                    )
                if issues:
                    feedback += " Issues: " + ", ".join(issues)
            else:
                feedback = (
                    "The previous answer draft was empty. Regenerate a concise "
                    "answer from the supplied repository context."
                )

            if attempt + 1 < MAX_ANSWER_ATTEMPTS:
                try:
                    answer = generate_answer(
                        question,
                        built_context,
                        state.get("query_intent", "specific"),
                        validation_feedback=feedback,
                    )
                except Exception as exc:
                    return _fallback(
                        state,
                        reason=f"Answer regeneration failed: {type(exc).__name__}.",
                        validator_available=True,
                    )

        return _fallback(
            state,
            reason="The answer remained unverified after one grounded revision.",
            validator_available=True,
        )

    except Exception as exc:
        print("Output Guardrail Error:", type(exc).__name__, str(exc))
        return _fallback(
            state,
            reason=f"Validation failed unexpectedly: {type(exc).__name__}.",
            validator_available=False,
        )
