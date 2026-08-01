# graphs/ingestion_graph.py
from langgraph.graph import StateGraph, END

from state.state import CodePilotState
from agents.repository_agent import repository_agent
from agents.parser_agent import parser_agent
from agents.dependency_graph_agent import dependency_graph_agent
from agents.embedding_agent import embedding_agent
from agents.project_saver_agent import project_saver_agent


def _build_ingestion_graph():
    graph = StateGraph(CodePilotState)

    graph.add_node("repository_agent", repository_agent)
    graph.add_node("parser_agent", parser_agent)
    graph.add_node("dependency_graph_agent", dependency_graph_agent)
    graph.add_node("embedding_agent", embedding_agent)
    graph.add_node("project_saver_agent", project_saver_agent)

    graph.set_entry_point("repository_agent")
    graph.add_edge("repository_agent", "parser_agent")
    graph.add_edge("parser_agent", "dependency_graph_agent")
    graph.add_edge("dependency_graph_agent", "embedding_agent")
    graph.add_edge("embedding_agent", "project_saver_agent")
    graph.add_edge("project_saver_agent", END)

    return graph.compile()


ingestion_graph = _build_ingestion_graph()