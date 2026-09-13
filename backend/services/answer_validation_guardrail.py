import json

from prompts.output_guardrail_prompt import SYSTEM_PROMPT
from services.llm_gateway import gateway


def evaluate_answer(
    question: str,
    context: str,
    generated_answer: str,
) -> dict:
    """
    Validate the generated answer before returning it to the user.

    The validator receives the exact repository context that was
    provided to the Answer Agent. This works for both:

    - Specific questions -> retrieved code context
    - Broad/project overview questions -> project overview context
    """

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
            "allow": bool(result["allow"]),
            "grounded": bool(result["grounded"]),
            "safe": bool(result["safe"]),
            "confidence": float(result["confidence"]),
            "issues": result.get("issues", []),
            "reason": result["reason"],
        }

    except Exception as e:

        print("Answer Validation Parser Error:", str(e))

        return {
            "allow": False,
            "grounded": False,
            "safe": False,
            "confidence": 0.0,
            "issues": ["PARSER_ERROR"],
            "reason": "Unable to parse validation response.",
        }