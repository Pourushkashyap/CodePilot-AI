# graphs/query_graph.py
from langgraph.graph import StateGraph, END


from state.state import CodePilotState
from agents.intent_router_agent import intent_router_agent
from agents.retriever_agent import retriever_agent
from agents.context_builder_agent import context_builder_agent
from agents.project_overview_context_agent import project_overview_context_agent
from agents.casual_response_agent import casual_response_agent
from agents.answer_agent import answer_agent
from agents.input_guardrail_agent import input_guardrail_agent
from agents.llm_input_guardrail_agent import llm_input_guardrail_agent
from agents.retrieval_guardrail_agent import retrieval_guardrail_agent
from agents.answer_validation_guardrail_agent import answer_validation_guardrail_agent
from agents.answer_cache_lookup_agent import answer_cache_lookup_agent
from agents.answer_cache_save_agent import answer_cache_save_agent
from agents.expanded_retriever_agent import expanded_retriever_agent

def _route_by_intent(state: CodePilotState) -> str:
    if state.get("error"):
        return "error"
    return state.get("query_intent", "specific")

def _route_after_input_guard(state: CodePilotState) -> str:
    """
    Routes after deterministic guardrail.
    """

    return state.get("guardrail_decision", "safe")

def _route_after_llm_guard(state: CodePilotState) -> str:
    """
    Routes after semantic LLM guardrail.
    """

    if state.get("guardrail_blocked"):
        return "blocked"

    return "continue"
           


def _route_after_retrieval_guard(state: CodePilotState) -> str:
    """
    Decide whether to answer, retry retrieval, or stop.
    """

    if state.get("error"):
        return "error"

    if state.get("retrieval_sufficient"):
        return "sufficient"

    attempts = state.get("retrieval_attempts", 1)

    # Only perform one expanded retrieval pass.
    if attempts < 2:
        return "expand"

    return "insufficient"
def _route_after_output_guard(state: CodePilotState) -> str:
    """
    Route after validating the generated answer.
    """

    if state.get("output_allowed"):
        return "allow"

    return "block"

def _route_after_cache_lookup(state: CodePilotState) -> str:
    """
    Route based on cache lookup.
    """

    if state.get("cache_hit"):
        return "hit"

    return "miss"        

def _build_query_graph():
    graph = StateGraph(CodePilotState)

    graph.add_node("intent_router_agent", intent_router_agent)
    graph.add_node("retriever_agent", retriever_agent)
    graph.add_node("context_builder_agent", context_builder_agent)
    graph.add_node("project_overview_context_agent", project_overview_context_agent)
    graph.add_node("casual_response_agent", casual_response_agent)
    graph.add_node("answer_agent", answer_agent)
    graph.add_node("input_guardrail_agent", input_guardrail_agent)
    graph.add_node("llm_input_guardrail_agent", llm_input_guardrail_agent)
    graph.add_node("retrieval_guardrail_agent", retrieval_guardrail_agent)
    graph.add_node("answer_validation_guardrail_agent", answer_validation_guardrail_agent)
    graph.add_node("answer_cache_lookup_agent", answer_cache_lookup_agent)
    graph.add_node("answer_cache_save_agent", answer_cache_save_agent) 
    graph.add_node("expanded_retriever_agent", expanded_retriever_agent)
    graph.set_entry_point("input_guardrail_agent")
    graph.add_conditional_edges(
        'input_guardrail_agent',
        _route_after_input_guard,
        {
            "block": END,
            "needs_llm": "llm_input_guardrail_agent",
            "safe": "answer_cache_lookup_agent",
        },
    )
    graph.add_conditional_edges(
        'llm_input_guardrail_agent',
        _route_after_llm_guard,
        {
            "blocked": END,
            "continue": "answer_cache_lookup_agent",
        },
    )
    graph.add_conditional_edges(
        "answer_cache_lookup_agent",
        _route_after_cache_lookup,
        {
            "hit": END,
            "miss": "intent_router_agent",
        },
    )

    graph.add_conditional_edges(
        "intent_router_agent",
        _route_by_intent,
        {
            "error": END,
            "specific": "retriever_agent",
            "broad": "project_overview_context_agent",
            "casual": "casual_response_agent",
        },
    )


    graph.add_edge("retriever_agent", "retrieval_guardrail_agent")
    graph.add_conditional_edges(
        "retrieval_guardrail_agent",
        _route_after_retrieval_guard,
        {
            "error": END,
            "sufficient": "context_builder_agent",
            "expand": "expanded_retriever_agent",
            "insufficient": END,
        },
    )

    graph.add_edge(
        "expanded_retriever_agent",
        "retrieval_guardrail_agent",
    )
    graph.add_edge("context_builder_agent", "answer_agent")
    graph.add_edge("project_overview_context_agent", "answer_agent")
    graph.add_edge("casual_response_agent", END)  # skips answer_agent entirely — already has final_answer
    graph.add_edge("answer_agent", "answer_validation_guardrail_agent")
    graph.add_conditional_edges(
        "answer_validation_guardrail_agent",
        _route_after_output_guard,
        {
            "allow": 'answer_cache_save_agent',
            "block": END,
        },
    )
    
    graph.add_edge("answer_cache_save_agent", END)
    
    return graph.compile()


query_graph = _build_query_graph()
