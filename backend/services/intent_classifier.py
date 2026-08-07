from prompts.intent_classification_prompt import SYSTEM_PROMPT
from services.llm_gateway import gateway


def classify_intent(
    question: str,
    project_name: str = "Current Repository",
) -> str:

    response = gateway.invoke(
        task="intent",
        messages=[
            {
                "role": "system",
                "content": SYSTEM_PROMPT,
            },
            {
                "role": "user",
                "content": f"""
Current Repository:
{project_name}

User Question:
{question}
""",
            },
        ],
        temperature=0,
    )

    result = response.content.strip().upper()

    if "PROJECT_OVERVIEW" in result:
        return "broad"

    if "CASUAL" in result:
        return "casual"

    return "specific"