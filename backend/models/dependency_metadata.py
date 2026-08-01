# models/dependency_metadata.py
from dataclasses import dataclass, field


@dataclass
class DependencyEdge:
    source_file: str
    target_file: str
    imported_names: list[str] = field(default_factory=list)


@dataclass
class DependencyGraphResult:
    edges: list[DependencyEdge] = field(default_factory=list)
    unresolved_imports: int = 0