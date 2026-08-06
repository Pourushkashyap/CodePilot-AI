# services/intent_classifier.py
import os
from groq import Groq
from prompts.intent_classification_prompt import SYSTEM_PROMPT

_client = Groq(api_key=os.environ["GROQ_API_KEY"])
_MODEL = "llama-3.3-70b-versatile"  # upgraded from llama-3.1-8b-instant for better nuance on ambiguous cases


def classify_intent(question: str,project_name: str = "Current Repository") -> str:
    response = _client.chat.completions.create(
        model=_MODEL,
        messages=[
        {"role": "system", "content": SYSTEM_PROMPT},
        {
            "role": "user",
            "content": f"""
        Current Repository:
        {project_name}

        User Question:
        {question}
        """
            },
        ],
        temperature=0,
        max_tokens=10,
    )
    result = response.choices[0].message.content.strip().upper()

    if "PROJECT_OVERVIEW" in result:
        return "broad"
    if "CASUAL" in result:
        return "casual"
    return "specific"