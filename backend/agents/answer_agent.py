# agents/answer_agent.py
from services.answer_generator import generate_answer
from state.state import CodePilotState


def answer_agent(state: CodePilotState) -> CodePilotState:
    if state.get("error"):
        return state

    try:
        user_query = state.get("user_query")
        built_context = state.get("built_context")
        intent = state.get("query_intent", "specific")

        if not user_query:
            raise ValueError("No user_query found in state.")

        if not built_context:
            raise ValueError("No built_context found — run a context-building agent first.")

        answer = generate_answer(user_query, built_context, intent)

        return {
            **state,
            "final_answer": answer,
            "answer_generated": True,
            "error": None,
        }

    except Exception as e:
        return {
            **state,
            "answer_generated": False,
            "error": str(e),
        }