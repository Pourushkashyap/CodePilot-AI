import json

from prompts.output_guardrail_prompt import SYSTEM_PROMPT
from services.llm_gateway import gateway


def evaluate_answer(
    question: str,
    retrieved_chunks: list[dict],
    generated_answer: str,
) -> dict:
    """
    Validate the generated answer before returning it to the user.
    """

    context = []

    for chunk in retrieved_chunks:

        context.append(
            f"""
File: {chunk.get("relative_path")}

Type: {chunk.get("chunk_type")}

Name: {chunk.get("name")}

Snippet:
{chunk.get("text", "")[:300]}
"""
        )

    user_prompt = f"""
User Question

{question}

--------------------------------------------------

Retrieved Repository Context

{chr(10).join(context)}

--------------------------------------------------

Generated Answer

{generated_answer}
"""

    response = gateway.invoke(
        task="answer_validation",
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

    print("=" * 60)
    print("Answer Validation Guard")
    print(raw)
    print("=" * 60)

    try:

        result = json.loads(raw)

        return {
            "allow": result["allow"],
            "grounded": result["grounded"],
            "safe": result["safe"],
            "confidence": float(result["confidence"]),
            "issues": result.get("issues", []),
            "reason": result["reason"],
        }

    except Exception:

        return {
            "allow": False,
            "grounded": False,
            "safe": False,
            "confidence": 0.0,
            "issues": ["PARSER_ERROR"],
            "reason": "Unable to parse validation response.",
        }