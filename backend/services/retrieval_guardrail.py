import json

from prompts.retrieval_guardrail_prompt import SYSTEM_PROMPT
from services.llm_gateway import gateway


def evaluate_retrieval(
    question: str,
    retrieved_chunks: list[dict],
) -> dict:
    """
    Evaluate whether the retrieved chunks are sufficient
    to answer the user's question.
    """

    if not retrieved_chunks:
        return {
            "decision": "INSUFFICIENT",
            "confidence": 0.0,
            "reason": "No chunks were retrieved.",
        }

    context = []

    for i, chunk in enumerate(retrieved_chunks, start=1):
        context.append(
            f"""
Chunk {i}

File: {chunk["relative_path"]}

Type: {chunk["chunk_type"]}

Name: {chunk["name"]}

Content:
{chunk["text"]}
"""
        )

    user_prompt = f"""
User Question

{question}

------------------------------------

Retrieved Context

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

        return {
            "decision": result["decision"],
            "confidence": float(result["confidence"]),
            "reason": result["reason"],
        }

    except Exception:
        return {
            "decision": "INSUFFICIENT",
            "confidence": 0.0,
            "reason": "Unable to parse retrieval evaluation.",
        }