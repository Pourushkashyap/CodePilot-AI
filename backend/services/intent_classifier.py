import os

from groq import Groq

from prompts.intent_classification_prompt import SYSTEM_PROMPT

_client = Groq(api_key=os.environ["GROQ_API_KEY"])
_MODEL = "llama-3.1-8b-instant"  # small/fast model — classification doesn't need the 70b model


def classify_intent(question: str) -> str:
    """
    Returns "broad" for project-overview questions, "specific" for targeted ones.
    """
    response = _client.chat.completions.create(
        model=_MODEL,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": question},
        ],
        temperature=0,
        max_tokens=10,
    )

    result = response.choices[0].message.content.strip().upper()

    if "PROJECT_OVERVIEW" in result:
        return "broad"

    return "specific"