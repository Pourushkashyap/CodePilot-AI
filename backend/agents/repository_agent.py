# agents/repository_agent.py

from pathlib import Path

from services.repository_service import ingest_repository
from services.repository_resolver import resolve_repository, extract_repo_name
from services.project_store import find_project_by_source
from state.state import CodePilotState


def repository_agent(state: CodePilotState) -> CodePilotState:
    if state.get("error"):
        return state

    try:
        source = state.get("repository_url") or state.get("repository_path")

        if not source:
            raise ValueError(
                "Either repository_path or repository_url is required."
            )

        resolved_path = resolve_repository(source)
        repo_name = extract_repo_name(source)

        project, scan_result = ingest_repository(
            resolved_path,
            name_override=repo_name,
        )

        # ---------------------------------------------------------
        # IMPORTANT:
        # Reuse existing project_id when this repository already
        # exists for this user.
        # ---------------------------------------------------------

        existing_project_id = find_project_by_source(
            state["user_id"],
            source,
        )

        project_id = (
            existing_project_id
            if existing_project_id
            else project.project_id
        )

        return {
            **state,
            "source": source,
            "repository_path": str(resolved_path),

            # Reuse existing ID if available
            "project_id": project_id,

            "project_name": project.project_name,
            "project_type": project.project_type,

            "languages": sorted(scan_result.languages),
            "frameworks": sorted(scan_result.frameworks),

            "total_files": scan_result.total_files,
            "total_folders": scan_result.total_folders,

            "scanned_files": scan_result.files,

            "repository_scanned": True,
            "error": None,
        }

    except Exception as e:

        return {
            **state,
            "repository_scanned": False,
            "error": str(e),
        }