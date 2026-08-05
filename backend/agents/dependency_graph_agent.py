# agents/dependency_graph_agent.py
from services.dependency_resolver import build_dependency_graph
from services.dependency_store import save_dependencies
from state.state import CodePilotState


def dependency_graph_agent(state: CodePilotState) -> CodePilotState:
    if state.get("error"):
        return state
    try:
        parsed_files = state.get("parsed_files")
        project_id = state.get("project_id")
        if not parsed_files or not project_id:
            raise ValueError("Missing parsed_files or project_id.")
        result = build_dependency_graph(parsed_files)
        save_dependencies(project_id, result.edges)
        return {**state, "total_dependency_edges": len(result.edges), "dependency_graph_built": True, "error": None}
    except Exception as e:
        return {**state, "dependency_graph_built": False, "error": str(e)}