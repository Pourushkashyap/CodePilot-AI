from prompts.casual_response_prompt import (
    SYSTEM_PROMPT,
    build_user_prompt,
)

from services.llm_gateway import gateway
from state.state import CodePilotState


def casual_response_agent(state: CodePilotState) -> CodePilotState:
    """
    Handles greetings, small talk, and general programming questions.
    """

    if state.get("error"):
        return state

    try:
        user_query = state.get("user_query")
        project_name = state.get("project_name", "this project")

        user_prompt = build_user_prompt(
            user_query,
            project_name,
        )

        response = gateway.invoke(
            task="casual",
            temperature=0.5,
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

        return {
            **state,
            "final_answer": response.content,
            "answer_generated": True,
            "error": None,
        }

    except Exception as e:

        return {
            **state,
            "answer_generated": False,
            "error": str(e),
        }