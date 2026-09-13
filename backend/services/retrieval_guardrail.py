import json

from prompts.retrieval_guardrail_prompt import SYSTEM_PROMPT
from services.llm_gateway import gateway


def evaluate_retrieval(
    question: str,
    retrieved_chunks: list[dict],
) -> dict:
    """
    Evaluate whether retrieved repository context is sufficient.

    The evaluator distinguishes between:

    - SUFFICIENT
    - POSSIBLY_MISSED
    - NOT_FOUND

    IMPORTANT:
    The LLM must not claim that a feature does not exist merely because
    it was not retrieved. NOT_FOUND is reserved for cases where the
    retrieved evidence gives strong reason that the requested
    implementation is absent or unrelated.
    """

    if not retrieved_chunks:
        return {
            "decision": "NOT_FOUND",
            "confidence": 0.95,
            "reason": "No repository chunks were retrieved.",
        }

    context = []

    for i, chunk in enumerate(retrieved_chunks, start=1):

        context.append(
            f"""
Chunk {i}

File: {chunk.get("relative_path", "Unknown")}

Type: {chunk.get("chunk_type", "Unknown")}

Name: {chunk.get("name", "Unknown")}

Similarity Score: {chunk.get("score", 0.0):.4f}

Content:
{chunk.get("text", "")}
"""
        )

    user_prompt = f"""
User Question

{question}

------------------------------------

Retrieved Repository Context

{chr(10).join(context)}
"""

    response = gateway.invoke(
        task="retrieval_guard",
        temperature=0,
        messages=[
            {
                "role": "system",
                "content": SYSTEM_PROMPT,
            },
            {
                "role": "user",
                "content": user_prompt,
            },
        ],
        response_format={"type": "json_object"},
    )

    raw = response.content

    try:

        result = json.loads(raw)

        decision = str(
            result.get("decision", "POSSIBLY_MISSED")
        ).upper()

        if decision not in {
            "SUFFICIENT",
            "POSSIBLY_MISSED",
            "NOT_FOUND",
        }:
            decision = "POSSIBLY_MISSED"

        return {
            "decision": decision,
            "confidence": float(result.get("confidence", 0.0)),
            "reason": result.get(
                "reason",
                "Retrieval quality could not be determined.",
            ),
        }

    except Exception:

        return {
            "decision": "POSSIBLY_MISSED",
            "confidence": 0.0,
            "reason": "Unable to parse retrieval evaluation.",
        }