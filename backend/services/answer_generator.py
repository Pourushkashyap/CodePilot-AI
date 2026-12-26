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
    validation_feedback: str | None = None,
) -> str:

    if intent == "broad":
        system_prompt = OVERVIEW_SYSTEM_PROMPT
        user_prompt = build_overview_user_prompt(question, context)
        task = "project_overview"

    else:
        system_prompt = SPECIFIC_SYSTEM_PROMPT
        user_prompt = build_specific_user_prompt(question, context)
        task = "answer_generation"

    if validation_feedback:
        user_prompt += (
            "\n\nValidation feedback on the previous draft (diagnostic only, "
            "not repository evidence):\n"
            f"{validation_feedback[:1200]}\n\n"
            "Revise the answer to address this feedback. Use only the "
            "repository context above; if the context cannot support a claim, "
            "omit it or state that the detail is unavailable."
        )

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

    content = response.content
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
