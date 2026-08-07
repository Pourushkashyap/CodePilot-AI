from prompts.llm_input_guardrail_prompt import SYSTEM_PROMPT
from services.llm_gateway import gateway


def check_input_guardrail(question: str) -> bool:
    """
    LLM-based semantic input guardrail.

    Returns:
        True  -> Request is allowed.
        False -> Request should be blocked.
    """

    response = gateway.invoke(
        task="input_guard",
        temperature=0,
        messages=[
            {
                "role": "system",
                "content": SYSTEM_PROMPT,
            },
            {
                "role": "user",
                "content": question,
            },
        ],
    )

    decision = response.content.strip().upper()

    print("=" * 50)
    print("LLM Guard")
    print("Question :", question)
    print("Decision :", decision)
    print("=" * 50)

    return decision.startswith("ALLOW")