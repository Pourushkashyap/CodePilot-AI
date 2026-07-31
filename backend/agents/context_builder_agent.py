# agents/context_builder_agent.py
from pathlib import Path

from services.context_builder import build_structured_context
from state.state import CodePilotState


def context_builder_agent(state: CodePilotState) -> CodePilotState:
    if state.get("error"):
        return state

    try:
        retrieved_chunks = state.get("retrieved_chunks")
        repository_path = state.get("repository_path")

        if retrieved_chunks is None:
            raise ValueError("No retrieved_chunks found — run Retriever Agent first.")

        if not repository_path:
            raise ValueError("No repository_path found in state.")

        built_context = build_structured_context(
            project_name=state.get("project_name", "Unknown"),
            project_type=state.get("project_type", "Unknown"),
            languages=state.get("languages", []),
            frameworks=state.get("frameworks", []),
            total_files=state.get("total_files", 0),
            total_folders=state.get("total_folders", 0),
            retrieved_chunks=retrieved_chunks,
            repository_path=Path(repository_path),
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