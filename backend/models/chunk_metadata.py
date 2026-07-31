# models/chunk_metadata.py
from dataclasses import dataclass, field


@dataclass
class CodeChunk:
    chunk_id: str
    project_id: str
    file_id: str
    relative_path: str
    language: str
    chunk_type: str
    name: str
    text: str
    line_start: int
    line_end: int
    embedding: list[float] = field(default_factory=list)


@dataclass
class ChunkingResult:
    chunks: list[CodeChunk] = field(default_factory=list)
    total_chunks: int = 0
    embedding_failures: int = 0