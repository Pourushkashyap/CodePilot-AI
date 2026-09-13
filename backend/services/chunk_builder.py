# services/chunk_builder.py

import hashlib
from pathlib import Path

from models.chunk_metadata import CodeChunk
from models.parsed_metadata import ParsedFile
from services.source_reader import read_source_snippet


def _make_chunk_id(
    project_id: str,
    relative_path: str,
    chunk_type: str,
    name: str,
    line_start: int,
) -> str:
    raw = (
        f"{project_id}::{relative_path}::"
        f"{chunk_type}::{name}::{line_start}"
    )

    return hashlib.sha256(
        raw.encode("utf-8")
    ).hexdigest()[:32]


def build_chunks(
    parsed_files: list[ParsedFile],
    project_id: str,
    repository_path: Path | None = None,
) -> list[CodeChunk]:

    chunks: list[CodeChunk] = []

    for parsed in parsed_files:

        if parsed.parse_error:
            continue

        chunks.extend(
            _chunks_from_functions(
                parsed,
                project_id,
                repository_path,
            )
        )

        chunks.extend(
            _chunks_from_classes(
                parsed,
                project_id,
                repository_path,
            )
        )

        chunks.extend(
            _chunks_from_routes(
                parsed,
                project_id,
                repository_path,
            )
        )

    return chunks


def _chunks_from_functions(
    parsed: ParsedFile,
    project_id: str,
    repository_path: Path | None,
) -> list[CodeChunk]:

    chunks = []

    for func in parsed.functions:

        if repository_path:
            source_code = read_source_snippet(
                repository_path=repository_path,
                relative_path=parsed.relative_path,
                line_start=func.line_start,
                line_end=func.line_end,
            )
        else:
            source_code = "(source unavailable)"

        text = (
            f"Function: {func.name}\n"
            f"File: {parsed.relative_path}\n"
            f"Language: {parsed.language}\n"
            f"Parameters: "
            f"{', '.join(func.parameters) if func.parameters else 'none'}\n"
            f"Async: {func.is_async}\n\n"
            f"Source Code:\n"
            f"{source_code}"
        )

        chunks.append(
            CodeChunk(
                chunk_id=_make_chunk_id(
                    project_id,
                    parsed.relative_path,
                    "function",
                    func.name,
                    func.line_start,
                ),
                project_id=project_id,
                file_id=parsed.file_id,
                relative_path=parsed.relative_path,
                language=parsed.language,
                chunk_type="function",
                name=func.name,
                text=text,
                line_start=func.line_start,
                line_end=func.line_end,
            )
        )

    return chunks


def _chunks_from_classes(
    parsed: ParsedFile,
    project_id: str,
    repository_path: Path | None,
) -> list[CodeChunk]:

    chunks = []

    for cls in parsed.classes:

        methods_text = (
            ", ".join(cls.methods)
            if cls.methods
            else "none"
        )

        if repository_path:
            source_code = read_source_snippet(
                repository_path=repository_path,
                relative_path=parsed.relative_path,
                line_start=cls.line_start,
                line_end=cls.line_end,
            )
        else:
            source_code = "(source unavailable)"

        text = (
            f"Class: {cls.name}\n"
            f"File: {parsed.relative_path}\n"
            f"Language: {parsed.language}\n"
            f"Methods: {methods_text}\n\n"
            f"Source Code:\n"
            f"{source_code}"
        )

        chunks.append(
            CodeChunk(
                chunk_id=_make_chunk_id(
                    project_id,
                    parsed.relative_path,
                    "class",
                    cls.name,
                    cls.line_start,
                ),
                project_id=project_id,
                file_id=parsed.file_id,
                relative_path=parsed.relative_path,
                language=parsed.language,
                chunk_type="class",
                name=cls.name,
                text=text,
                line_start=cls.line_start,
                line_end=cls.line_end,
            )
        )

    return chunks


def _chunks_from_routes(
    parsed: ParsedFile,
    project_id: str,
    repository_path: Path | None,
) -> list[CodeChunk]:

    chunks = []

    for route in parsed.routes:

        name = f"{route.method} {route.path}"

        if repository_path:
            source_code = read_source_snippet(
                repository_path=repository_path,
                relative_path=parsed.relative_path,
                line_start=route.line,
                line_end=route.line,
            )
        else:
            source_code = "(source unavailable)"

        text = (
            f"API Route: {route.method} {route.path}\n"
            f"File: {parsed.relative_path}\n"
            f"Language: {parsed.language}\n\n"
            f"Source Code:\n"
            f"{source_code}"
        )

        chunks.append(
            CodeChunk(
                chunk_id=_make_chunk_id(
                    project_id,
                    parsed.relative_path,
                    "route",
                    name,
                    route.line,
                ),
                project_id=project_id,
                file_id=parsed.file_id,
                relative_path=parsed.relative_path,
                language=parsed.language,
                chunk_type="route",
                name=name,
                text=text,
                line_start=route.line,
                line_end=route.line,
            )
        )

    return chunks