# agents/project_saver_agent.py
from config import DATABASE_PATH
from services.chunk_store import init_db
from services.project_store import save_project
from state.state import CodePilotState


def project_saver_agent(state: CodePilotState) -> CodePilotState:
    if state.get("error"):
        return state

    try:
        init_db(DATABASE_PATH)

        save_project(
            db_path=DATABASE_PATH,
            project_id=state["project_id"],
            user_id=state["user_id"],
            project_name=state["project_name"],
            project_type=state["project_type"],
            repository_path=state["repository_path"],
            source=state["source"],
            languages=state.get("languages", []),
            frameworks=state.get("frameworks", []),
            total_files=state.get("total_files", 0),
            total_folders=state.get("total_folders", 0),
        )

        return {**state, "project_saved": True, "error": None}

    except Exception as e:
        return {**state, "project_saved": False, "error": str(e)}