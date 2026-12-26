import json
import math

from prompts.output_guardrail_prompt import SYSTEM_PROMPT
from services.llm_gateway import gateway


_VALIDATION_RESPONSE_FORMAT = {
    "type": "json_schema",
    "json_schema": {
        "name": "answer_validation",
        "strict": True,
        "schema": {
            "type": "object",
            "properties": {
                "allow": {"type": "boolean"},
                "grounded": {"type": "boolean"},
                "safe": {"type": "boolean"},
                "confidence": {"type": "number"},
                "issues": {"type": "array", "items": {"type": "string"}},
                "reason": {"type": "string"},
            },
            "required": [
                "allow",
                "grounded",
                "safe",
                "confidence",
                "issues",
                "reason",
            ],
            "additionalProperties": False,
        },
    },
}


class AnswerValidationUnavailable(RuntimeError):
    """Raised when the validation model cannot return a usable decision."""


def _response_text(content) -> str:
    if isinstance(content, str):
        return content

    if isinstance(content, list):
        parts = []
        for block in content:
            if isinstance(block, str):
                parts.append(block)
            elif isinstance(block, dict) and block.get("type", "text") in {
                "text",
                "output_text",
            }:
                text = block.get("text")
                if isinstance(text, str):
                    parts.append(text)
        return "\n".join(parts)

    return ""


def _parse_json_object(raw: str) -> dict:
    candidate = raw.strip()
    if candidate.startswith("```"):
        candidate = candidate.split("\n", 1)[-1]
        if candidate.rstrip().endswith("```"):
            candidate = candidate.rstrip()[:-3].rstrip()

    try:
        parsed = json.loads(candidate)
        if isinstance(parsed, dict):
            return parsed
    except json.JSONDecodeError:
        pass

    # Compatible models can wrap JSON in a short preamble or trailing text.
    decoder = json.JSONDecoder()
    for index, char in enumerate(candidate):
        if char != "{":
            continue
        try:
            parsed, _ = decoder.raw_decode(candidate[index:])
        except json.JSONDecodeError:
            continue
        if isinstance(parsed, dict):
            return parsed

    raise ValueError("Validator response did not contain a JSON object.")


def _validate_schema(result: dict) -> dict:
    for field in ("allow", "grounded", "safe"):
        if type(result.get(field)) is not bool:
            raise ValueError(f"Validator field '{field}' must be a boolean.")

    confidence = result.get("confidence")
    if (
        isinstance(confidence, bool)
        or not isinstance(confidence, (int, float))
        or not math.isfinite(confidence)
        or not 0 <= confidence <= 1
    ):
        raise ValueError("Validator confidence must be a number from 0 to 1.")

    reason = result.get("reason")
    if not isinstance(reason, str) or not reason.strip():
        raise ValueError("Validator reason must be a non-empty string.")

    issues = result.get("issues", [])
    if not isinstance(issues, list) or any(not isinstance(issue, str) for issue in issues):
        raise ValueError("Validator issues must be a list of strings.")

    return {
        "allow": result["allow"],
        "grounded": result["grounded"],
        "safe": result["safe"],
        "confidence": float(confidence),
        "issues": issues,
        "reason": reason.strip(),
    }


def evaluate_answer(
    question: str,
    context: str,
    generated_answer: str,
) -> dict:
    """Validate an answer against the exact repository context supplied to it."""
    repository_context = context.strip() if context else "(No repository context was provided.)"

    user_prompt = f"""
User Question

{question}

--------------------------------------------------

Repository Context Used For Answer

{repository_context}

--------------------------------------------------

Generated Answer

{generated_answer}
"""

    last_error = None
    for attempt in range(2):
        try:
            response = gateway.invoke(
                task="answer_validation",
                temperature=0,
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": user_prompt},
                ],
                response_format=_VALIDATION_RESPONSE_FORMAT,
                # Keep retries bounded here instead of multiplying them by
                # the gateway's provider retry loop.
                max_retries=1,
            )
            raw = _response_text(getattr(response, "content", None))
            if not raw.strip():
                raise ValueError("Validator returned an empty response.")
            return _validate_schema(_parse_json_object(raw))
        except Exception as exc:
            last_error = exc
            print(
                "Answer Validation Guard retry",
                f"{attempt + 1}/2: {type(exc).__name__}",
            )

    raise AnswerValidationUnavailable(
        "The validation model did not return a usable structured decision."
    ) from last_error
