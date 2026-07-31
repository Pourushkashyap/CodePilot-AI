# agents/intent_router_agent.py
from services.intent_classifier import classify_intent
from state.state import CodePilotState


def intent_router_agent(state: CodePilotState) -> CodePilotState:
    if state.get("error"):
        return state

    try:
        user_query = state.get("user_query")

        if not user_query:
            raise ValueError("No user_query found in state.")

        intent = classify_intent(user_query)

        return {
            **state,
            "query_intent": intent,
            "error": None,
        }

    except Exception as e:
        return {
            **state,
            "error": str(e),
        }