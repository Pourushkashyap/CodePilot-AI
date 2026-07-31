# services/answer_generator.py
import os

from groq import Groq

from prompts.answer_generation_prompt import (
    SYSTEM_PROMPT as SPECIFIC_SYSTEM_PROMPT,
    build_user_prompt as build_specific_user_prompt,
)
from prompts.project_overview_prompt import (
    SYSTEM_PROMPT as OVERVIEW_SYSTEM_PROMPT,
    build_user_prompt as build_overview_user_prompt,
)

_client = Groq(api_key=os.environ["GROQ_API_KEY"])
_MODEL = "llama-3.3-70b-versatile"


def generate_answer(question: str, context: str, intent: str = "specific") -> str:
    if intent == "broad":
        system_prompt = OVERVIEW_SYSTEM_PROMPT
        user_prompt = build_overview_user_prompt(question, context)
    else:
        system_prompt = SPECIFIC_SYSTEM_PROMPT
        user_prompt = build_specific_user_prompt(question, context)

    response = _client.chat.completions.create(
        model=_MODEL,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        temperature=0.2,
    )

    return response.choices[0].message.content