# agents/casual_response_agent.py
import os
from groq import Groq

from prompts.casual_response_prompt import SYSTEM_PROMPT, build_user_prompt
from state.state import CodePilotState

_client = Groq(api_key=os.environ["GROQ_API_KEY"])
_MODEL = "llama-3.1-8b-instant"  # small/fast model — casual replies don't need the 70b model


def casual_response_agent(state: CodePilotState) -> CodePilotState:
    if state.get("error"):
        return state

    try:
        user_query = state.get("user_query")
        project_name = state.get("project_name", "this project")

        user_prompt = build_user_prompt(user_query, project_name)

        response = _client.chat.completions.create(
            model=_MODEL,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_prompt},
            ],
            temperature=0.5,
        )

        return {
            **state,
            "final_answer": response.choices[0].message.content,
            "answer_generated": True,
            "error": None,
        }

    except Exception as e:
        return {**state, "answer_generated": False, "error": str(e)}