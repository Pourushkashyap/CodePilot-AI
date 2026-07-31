from services.project_overview_builder import build_project_overview_context
from state.state import CodePilotState


def project_overview_context_agent(state: CodePilotState) -> CodePilotState:
    if state.get("error"):
        return state

    try:
        project_id = state.get("project_id")

        if not project_id:
            raise ValueError("No project_id found in state.")

        built_context = build_project_overview_context(
            project_name=state.get("project_name", "Unknown"),
            project_type=state.get("project_type", "Unknown"),
            languages=state.get("languages", []),
            frameworks=state.get("frameworks", []),
            total_files=state.get("total_files", 0),
            total_folders=state.get("total_folders", 0),
            project_id=project_id,
        )

        return {
            **state,
            "built_context": built_context,
            "context_built": True,
            "error": None,
        }

    except Exception as e:
        return {
            **state,
            "context_built": False,
            "error": str(e),
        }