from fastapi import FastAPI, UploadFile
from pydantic import BaseModel
import tempfile
from pathlib import Path
import uuid
from graph import graph
from langgraph.types import Command
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],   
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)



class DebugRequest(BaseModel):
    code: str          
    filename: str = "sample.py"

@app.post("/api/debug")
async def debug_code(request: DebugRequest):
   
    temp_dir = tempfile.mkdtemp()
    project_path = temp_dir
    entry_file = request.filename

    file_path = Path(temp_dir) / request.filename
    file_path.parent.mkdir(parents=True, exist_ok=True)   
    file_path.write_text(request.code)

    
    initial_state = {
        "project_path": project_path,
        "entry_file": entry_file,
        "error": None, "source_context": None, "diagnosis": None,
        "retrieved_context": [], "proposed_patch": None, "validation": None,
        "test_result": None, "regression_result": None, "regression_analysis": None,
        "stdout": "", "stderr": "", "exit_code": 0, "status": "",
        "retry_count": 0, "risk_level": None
    }

    
    config = {"configurable": {"thread_id": str(uuid.uuid4())}}
    try:
        result = graph.invoke(initial_state, config=config)
    except Exception as e:
        return {"status": "error", "message": str(e)}

    
    state_snapshot = graph.get_state(config)

    if state_snapshot.next:  
        return {
            "status": "awaiting_approval",
            "thread_id": config["configurable"]["thread_id"],
            "patch_summary": result["proposed_patch"].summary,
            "diff": result["proposed_patch"].modified_function,
            "risk_level": result["risk_level"]
        }

    return {
        "status": result["status"],
        "error": result.get("error"),
        "diagnosis": result.get("diagnosis"),
        "patch": result.get("proposed_patch"),
        "test_result": result.get("test_result"),
        "risk_level": result.get("risk_level"),
        "thread_id": config["configurable"]["thread_id"]  
    }
    
class ApprovalRequest(BaseModel):
    thread_id: str
    decision: str 

@app.post("/api/approve")
async def approve_patch(request: ApprovalRequest):
    config = {"configurable": {"thread_id": request.thread_id}}

    try:
        result = graph.invoke(Command(resume=request.decision), config=config)
    except Exception as e:
        return {"status": "error", "message": str(e)}

    return {
        "status": result["status"],
        "patch": result.get("proposed_patch")
    }    