# agents/repository_agent.py
from pathlib import Path

from services.repository_service import ingest_repository
from services.repository_resolver import resolve_repository, extract_repo_name
from state.state import CodePilotState


def repository_agent(state: CodePilotState) -> CodePilotState:
    if state.get("error"):
        return state

    try:
        source = state.get("repository_url") or state.get("repository_path")

        if not source:
            raise ValueError("Either repository_path or repository_url is required.")

        resolved_path = resolve_repository(source)
        repo_name = extract_repo_name(source)

        project, scan_result = ingest_repository(resolved_path, name_override=repo_name)

        return {
            **state,
            "source": source,
            "repository_path": str(resolved_path),
            "project_id": project.project_id,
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
        return {**state, "repository_scanned": False, "error": str(e)}