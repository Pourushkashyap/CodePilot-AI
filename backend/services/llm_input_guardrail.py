import os

from groq import Groq
from dotenv import load_dotenv
from prompts.llm_input_guardrail_prompt import SYSTEM_PROMPT

load_dotenv()

_client = Groq(api_key=os.environ["GROQ_API_KEY"])

_MODEL = "llama-3.1-8b-instant"


def check_input_guardrail(question: str) -> bool:

    response = _client.chat.completions.create(
        model=_MODEL,
        temperature=0,
        max_tokens=20,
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

    decision = response.choices[0].message.content.strip().upper()
    
    print("=" * 50)
    print("LLM Guard")
    print("Question:", question)
    print("Raw Response:", repr(decision))
    print("=" * 50)

    decision = decision.upper()
    
    return decision.startswith("ALLOW")