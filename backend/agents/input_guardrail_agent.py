from services.input_deterministic_guard import validate_input, GuardrailDecision
from state.state import CodePilotState

def input_guardrail_agent(state: CodePilotState) -> CodePilotState:
    if state.get("error"):
        return state
    try:
        user_query = state.get("user_query","")
        decision, reason = validate_input(user_query)
        
        print("=" * 50)
        print("Input Guard")
        print("Question:", user_query)
        print("Decision:", decision)
        print("Reason:", reason)
        print("=" * 50)
        
        if decision == GuardrailDecision.BLOCK:
            
            return {
                **state,
                "guardrail_decision": "block",
                "guardrail_reason": reason,
                "guardrail_blocked": True,
                "final_answer": reason,
                "error": None,
            }
        
        if decision == GuardrailDecision.NEEDS_LLM:

            return {
                **state,
                "guardrail_decision": "needs_llm",
                "guardrail_reason": reason,
                "guardrail_blocked": False,
                "error": None,
            }
        
        return {
            **state,
            "guardrail_decision": "safe",
            "guardrail_reason": None,
            "guardrail_blocked": False,
            "error":None,
        }  
    except Exception as e:
        return {
            **state,
            "guardrail_decision": "block",
            "guardrail_reason": str(e),
            "guardrail_blocked": True,
            "final_answer": "Unable to validate the request.",
            "error": None,
        }      