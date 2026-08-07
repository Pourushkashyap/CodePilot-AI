from prompts.answer_generation_prompt import (
    SYSTEM_PROMPT as SPECIFIC_SYSTEM_PROMPT,
    build_user_prompt as build_specific_user_prompt,
)

from prompts.project_overview_prompt import (
    SYSTEM_PROMPT as OVERVIEW_SYSTEM_PROMPT,
    build_user_prompt as build_overview_user_prompt,
)

from services.llm_gateway import gateway


def generate_answer(
    question: str,
    context: str,
    intent: str = "specific",
) -> str:

    if intent == "broad":
        system_prompt = OVERVIEW_SYSTEM_PROMPT
        user_prompt = build_overview_user_prompt(question, context)
        task = "project_overview"

    else:
        system_prompt = SPECIFIC_SYSTEM_PROMPT
        user_prompt = build_specific_user_prompt(question, context)
        task = "answer_generation"

    response = gateway.invoke(
        task=task,
        messages=[
            {
                "role": "system",
                "content": system_prompt,
            },
            {
                "role": "user",
                "content": user_prompt,
            },
        ],
        temperature=0.2,
    )

    return response.content