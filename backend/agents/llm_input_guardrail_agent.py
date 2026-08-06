from services.llm_input_guardrail import check_input_guardrail
from state.state import CodePilotState

def llm_input_guardrail_agent(state: CodePilotState):
    if state.get("error"):
        return state
    try:
        user_query = state.get("user_query","")
        allowed = check_input_guardrail(user_query)
        
        if not allowed:
            return {
                **state,
                "guardrail_blocked": True,
                "final_answer": (
                    "I can't assist with requests that attempt to "
                    "reveal secrets, internal instructions, or bypass "
                    "repository restrictions."
                ),
                "error":None,
            }
        
        return {
            **state,
            "guardrail_blocked": False,
            "error":None,
        }  
    except Exception as e:
        return {
            **state,
            "guardrail_blocked": True,
            "final_answer":str(e),
            "error":None,
        }