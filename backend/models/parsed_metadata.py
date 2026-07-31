from dataclasses import dataclass, field


@dataclass
class ImportInfo:
    module: str
    imported_names: list[str] = field(default_factory=list)
    line: int = 0


@dataclass
class FunctionInfo:
    name: str
    line_start: int
    line_end: int
    parameters: list[str] = field(default_factory=list)
    is_async: bool = False


@dataclass
class ClassInfo:
    name: str
    line_start: int
    line_end: int
    methods: list[str] = field(default_factory=list)


@dataclass
class RouteInfo:
    method: str          # GET, POST, etc.
    path: str
    line: int


@dataclass
class ParsedFile:
    file_id: str
    relative_path: str
    language: str
    imports: list[ImportInfo] = field(default_factory=list)
    functions: list[FunctionInfo] = field(default_factory=list)
    classes: list[ClassInfo] = field(default_factory=list)
    routes: list[RouteInfo] = field(default_factory=list)
    parse_error: str | None = None


@dataclass
class ParseResult:
    parsed_files: list[ParsedFile] = field(default_factory=list)
    total_functions: int = 0
    total_classes: int = 0
    total_routes: int = 0
    failed_files: int = 0