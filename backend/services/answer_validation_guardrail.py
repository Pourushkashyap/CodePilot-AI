import json
import os

from groq import Groq
from dotenv import load_dotenv

from prompts.output_guardrail_prompt import SYSTEM_PROMPT

load_dotenv()

_client = Groq(api_key=os.environ["GROQ_API_KEY"])

_MODEL = "llama-3.1-8b-instant"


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

    response = _client.chat.completions.create(
        model=_MODEL,
        temperature=0,
        response_format={"type": "json_object"},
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
    )

    raw = response.choices[0].message.content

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