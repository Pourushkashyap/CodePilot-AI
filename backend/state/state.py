# state/state.py
from typing import TypedDict

from models.file_metadata import FileMetadata
from models.parsed_metadata import ParsedFile
from models.chunk_metadata import CodeChunk
from typing import Literal

GuardrailDecision = Literal["block", "needs_llm", "safe"]

class CodePilotState(TypedDict):
    user_id: str
    repository_path: str | None
    repository_url: str | None
    zip_path: str | None
    source: str | None
    
    
    project_id: str
    project_name: str
    project_type: str

    total_files: int
    total_folders: int

    parsed_files: list[ParsedFile]
    total_functions: int
    total_classes: int
    total_routes: int
    parsing_failed_files: int
    repository_parsed: bool

    languages: list[str]
    frameworks: list[str]

    chunks: list[CodeChunk]
    total_chunks: int
    repository_embedded: bool

    project_saved: bool

    user_query: str | None
    query_intent: str | None

    retrieved_chunks: list[dict]
    retrieval_done: bool
    
    retrieval_sufficient: bool
    retrieval_confidence: float
    retrieval_reason: str
    
    retrieval_status: str
    retrieval_attempts: int
    retrieval_max_score: float

    built_context: str | None
    context_built: bool
    
    guardrail_blocked:bool
    guardrail_decision: GuardrailDecision 
    guardrail_reason: str | None

    final_answer: str | None
    answer_generated: bool
    
    total_dependency_edges: int
    dependency_graph_built: bool

    scanned_files: list[FileMetadata]

    repository_scanned: bool
    
    total_call_edges: int
    call_graph_built: bool
    
    total_dependency_edges: int
    dependency_graph_built: bool
    
    output_allowed: bool
    output_grounded: bool
    output_safe: bool
    output_confidence: float
    output_issues: list[str]
    output_reason: str
    
    cache_hit: bool
    sources: list[dict]
    cache_saved: bool

    error: str | None