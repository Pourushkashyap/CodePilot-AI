import re

from fastapi import FastAPI, HTTPException, Depends
from pydantic import BaseModel, field_validator

from config import DATABASE_PATH
from graphs.ingestion_graph import ingestion_graph
from graphs.query_graph import query_graph
from services.chunk_store import init_db
from services.project_store import load_project, list_projects, find_project_by_source
from services.chat_store import save_message, get_messages
from services.user_store import init_users_table, create_user, get_user_by_email
from services.security import hash_password, verify_password, create_access_token
from services.auth_dependency import get_current_user
from services.dependency_store import (
    init_dependencies_table,
    get_dependents,
    get_dependencies_of,
    find_circular_dependencies,
    find_file_by_partial_name,
)

app = FastAPI(title="CodePilot AI")

init_db(DATABASE_PATH)
init_users_table(DATABASE_PATH)
init_dependencies_table(DATABASE_PATH)

_EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


class RegisterRequest(BaseModel):
    email: str
    password: str

    @field_validator("email")
    @classmethod
    def validate_email(cls, v):
        if not _EMAIL_PATTERN.match(v):
            raise ValueError("Invalid email format.")
        return v.lower()

    @field_validator("password")
    @classmethod
    def validate_password(cls, v):
        if len(v) < 8:
            raise ValueError("Password must be at least 8 characters.")
        return v


class LoginRequest(BaseModel):
    email: str
    password: str


class IngestRequest(BaseModel):
    source: str


class AskRequest(BaseModel):
    project_id: str
    question: str

class IngestRequest(BaseModel):
    source: str
    force: bool = False

@app.get("/")
def root():
    return {"status": "CodePilot AI is running", "docs": "/docs"}


@app.post("/register")
def register(request: RegisterRequest):
    existing = get_user_by_email(DATABASE_PATH, request.email)

    if existing:
        raise HTTPException(status_code=400, detail="Email already registered.")

    hashed = hash_password(request.password)
    user_id = create_user(DATABASE_PATH, request.email, hashed)

    token = create_access_token(user_id, request.email)

    return {"access_token": token, "token_type": "bearer", "user_id": user_id, "email": request.email}


@app.post("/login")
def login(request: LoginRequest):
    user = get_user_by_email(DATABASE_PATH, request.email.lower())

    if user is None or not verify_password(request.password, user["hashed_password"]):
        raise HTTPException(status_code=401, detail="Incorrect email or password.")

    token = create_access_token(user["user_id"], user["email"])

    return {"access_token": token, "token_type": "bearer", "user_id": user["user_id"], "email": user["email"]}


@app.post("/ingest")
def ingest_repository(request: IngestRequest, current_user: dict = Depends(get_current_user)):
    user_id = current_user["user_id"]

    existing_project_id = find_project_by_source(DATABASE_PATH, user_id, request.source)

    if existing_project_id and not request.force:
        project = load_project(DATABASE_PATH, existing_project_id, user_id)
        return {
            "project_id": project["project_id"],
            "project_name": project["project_name"],
            "project_type": project["project_type"],
            "languages": project["languages"],
            "frameworks": project["frameworks"],
            "total_files": project["total_files"],
            "total_folders": project["total_folders"],
            "resumed": True,
        }

    # force=True, or genuinely new: run the full pipeline
    initial_state = {
        "user_id": user_id,
        "repository_path": request.source if not request.source.startswith(("http://", "https://", "git@")) else None,
        "repository_url": request.source if request.source.startswith(("http://", "https://", "git@")) else None,
        "zip_path": None,
        "error": None,
    }

    result = ingestion_graph.invoke(initial_state)

    if result.get("error"):
        raise HTTPException(status_code=400, detail=result["error"])

    return {
        "project_id": result["project_id"],
        "project_name": result["project_name"],
        "project_type": result["project_type"],
        "languages": result["languages"],
        "frameworks": result["frameworks"],
        "total_files": result["total_files"],
        "total_folders": result["total_folders"],
        "total_chunks": result["total_chunks"],
        "total_dependency_edges": result.get("total_dependency_edges", 0),
        "resumed": False,
    }


@app.post("/ask")
def ask_question(request: AskRequest, current_user: dict = Depends(get_current_user)):
    user_id = current_user["user_id"]

    project = load_project(DATABASE_PATH, request.project_id, user_id)

    if project is None:
        raise HTTPException(status_code=404, detail="Project not found. Ingest it first via /ingest.")

    initial_state = {
        "project_id": project["project_id"],
        "project_name": project["project_name"],
        "project_type": project["project_type"],
        "repository_path": project["repository_path"],
        "languages": project["languages"],
        "frameworks": project["frameworks"],
        "total_files": project["total_files"],
        "total_folders": project["total_folders"],
        "user_query": request.question,
        "error": None,
    }

    result = query_graph.invoke(initial_state)

    if result.get("error"):
        raise HTTPException(status_code=400, detail=result["error"])

    sources = [
        {"file": c["relative_path"], "name": c["name"], "type": c["chunk_type"]}
        for c in result.get("retrieved_chunks", [])
    ]

    save_message(DATABASE_PATH, request.project_id, "user", request.question)
    save_message(
        DATABASE_PATH, request.project_id, "assistant", result["final_answer"],
        intent=result.get("query_intent"), sources=sources,
    )

    return {
        "question": request.question,
        "intent": result.get("query_intent"),
        "answer": result["final_answer"],
        "sources": sources,
    }


@app.get("/projects")
def get_projects(current_user: dict = Depends(get_current_user)):
    return list_projects(DATABASE_PATH, current_user["user_id"])


@app.get("/projects/{project_id}/messages")
def get_project_messages(project_id: str, current_user: dict = Depends(get_current_user)):
    project = load_project(DATABASE_PATH, project_id, current_user["user_id"])

    if project is None:
        raise HTTPException(status_code=404, detail="Project not found.")

    return {
        "project": project,
        "messages": get_messages(DATABASE_PATH, project_id),
    }
    
    


@app.get("/dependencies/{project_id}/affected")
def get_affected_files(project_id: str, file: str, current_user: dict = Depends(get_current_user)):
    """If I modify `file`, which files are affected?"""
    project = load_project(DATABASE_PATH, project_id, current_user["user_id"])
    if project is None:
        raise HTTPException(status_code=404, detail="Project not found.")

    resolved_file = find_file_by_partial_name(DATABASE_PATH, project_id, file) or file

    return {
        "file": resolved_file,
        "affected_files": get_dependents(DATABASE_PATH, project_id, resolved_file),
    }


@app.get("/dependencies/{project_id}/imports")
def get_file_imports(project_id: str, file: str, current_user: dict = Depends(get_current_user)):
    """What does `file` import (within this project)?"""
    project = load_project(DATABASE_PATH, project_id, current_user["user_id"])
    if project is None:
        raise HTTPException(status_code=404, detail="Project not found.")

    resolved_file = find_file_by_partial_name(DATABASE_PATH, project_id, file) or file

    return {
        "file": resolved_file,
        "imports": get_dependencies_of(DATABASE_PATH, project_id, resolved_file),
    }


@app.get("/dependencies/{project_id}/circular")
def get_circular_dependencies(project_id: str, current_user: dict = Depends(get_current_user)):
    """Find circular import chains in the project."""
    project = load_project(DATABASE_PATH, project_id, current_user["user_id"])
    if project is None:
        raise HTTPException(status_code=404, detail="Project not found.")

    cycles = find_circular_dependencies(DATABASE_PATH, project_id)

    return {
        "has_circular_dependencies": len(cycles) > 0,
        "cycles": cycles,
    }    