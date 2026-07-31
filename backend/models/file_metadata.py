from dataclasses import dataclass, field

@dataclass
class FileMetadata:
    file_id: str
    absolute_path: str
    relative_path: str
    file_name: str
    extension: str
    language: str
    size: int
    checksum: str
    last_modified: float
    
    
@dataclass
class ScanResult:

    files: list[FileMetadata] = field(default_factory=list)

    languages: set[str] = field(default_factory=set)

    frameworks: set[str] = field(default_factory=set)

    total_files: int = 0

    total_folders: int = 0  
    
@dataclass
class ProjectInfo:
    project_id: str
    project_name: str
    project_type: str
    description: str | None = None      