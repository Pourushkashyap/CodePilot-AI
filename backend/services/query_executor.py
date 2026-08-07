from fastapi import HTTPException

from graphs.query_graph import query_graph
from services.chat_store import save_message
from services.project_store import load_project


def execute_query(
    *,
    project_id: str,
    question: str,
    user_id: str,
):
    """
    Executes the complete query pipeline.

    Shared by:
    - POST /ask
    - POST /ask/stream
    """

    project = load_project(project_id, user_id)

    if project is None:
        raise HTTPException(
            status_code=404,
            detail="Project not found. Ingest it first via /ingest.",
        )

    initial_state = {
        "project_id": project["project_id"],
        "project_name": project["project_name"],
        "project_type": project["project_type"],
        "repository_path": project["repository_path"],
        "languages": project["languages"],
        "frameworks": project["frameworks"],
        "total_files": project["total_files"],
        "total_folders": project["total_folders"],
        "user_query": question,
        "error": None,
    }

    result = query_graph.invoke(initial_state)

    if result.get("error"):
        raise HTTPException(
            status_code=400,
            detail=result["error"],
        )

    sources = [
        {
            "file": chunk["relative_path"],
            "name": chunk["name"],
            "type": chunk["chunk_type"],
        }
        for chunk in result.get("retrieved_chunks", [])
    ]

    save_message(
        project_id,
        "user",
        question,
    )

    save_message(
        project_id,
        "assistant",
        result["final_answer"],
        intent=result.get("query_intent"),
        sources=sources,
    )

    return result, sources