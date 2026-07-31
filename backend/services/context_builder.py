# services/context_builder.py
from pathlib import Path

from services.source_reader import read_source_snippet


def build_structured_context(
    project_name: str,
    project_type: str,
    languages: list[str],
    frameworks: list[str],
    total_files: int,
    total_folders: int,
    retrieved_chunks: list[dict],
    repository_path: Path,
) -> str:
    """
    Builds a structured, organized context block for the Answer Agent.
    Combines project-level metadata with the real source code of
    retrieved chunks, grouped by type for readability.
    """
    sections = []

    sections.append(_build_project_section(
        project_name, project_type, languages, frameworks, total_files, total_folders
    ))

    if not retrieved_chunks:
        sections.append("Relevant Code\n(No relevant chunks were retrieved for this question.)")
        return "\n\n".join(sections)

    sections.append(_build_relevant_files_section(retrieved_chunks))
    sections.append(_build_grouped_names_section(retrieved_chunks))
    sections.append(_build_code_context_section(retrieved_chunks, repository_path))

    return "\n\n".join(sections)


def _build_project_section(
    project_name: str,
    project_type: str,
    languages: list[str],
    frameworks: list[str],
    total_files: int,
    total_folders: int,
) -> str:
    return (
        "## Project Information\n"
        f"Name: {project_name}\n"
        f"Type: {project_type}\n"
        f"Languages: {', '.join(languages) if languages else 'Unknown'}\n"
        f"Frameworks: {', '.join(frameworks) if frameworks else 'Unknown'}\n"
        f"Total Files: {total_files}\n"
        f"Total Folders: {total_folders}"
    )


def _build_relevant_files_section(retrieved_chunks: list[dict]) -> str:
    # Preserve order of relevance, but de-duplicate file paths
    seen = set()
    files = []
    for chunk in retrieved_chunks:
        path = chunk["relative_path"]
        if path not in seen:
            seen.add(path)
            files.append(path)

    file_list = "\n".join(f"- {f}" for f in files)
    return f"## Relevant Files\n{file_list}"


def _build_grouped_names_section(retrieved_chunks: list[dict]) -> str:
    functions = [c["name"] for c in retrieved_chunks if c["chunk_type"] == "function"]
    classes = [c["name"] for c in retrieved_chunks if c["chunk_type"] == "class"]
    routes = [c["name"] for c in retrieved_chunks if c["chunk_type"] == "route"]

    parts = []

    if functions:
        parts.append("Relevant Functions\n" + "\n".join(f"- {f}()" for f in functions))
    if classes:
        parts.append("Relevant Classes\n" + "\n".join(f"- {c}" for c in classes))
    if routes:
        parts.append("Relevant Routes\n" + "\n".join(f"- {r}" for r in routes))

    return "## Code Structure\n" + "\n\n".join(parts) if parts else "## Code Structure\n(none found)"


def _build_code_context_section(retrieved_chunks: list[dict], repository_path: Path) -> str:
    blocks = []

    for i, chunk in enumerate(retrieved_chunks, start=1):
        source_code = read_source_snippet(
            repository_path,
            chunk["relative_path"],
            chunk["line_start"],
            chunk["line_end"],
        )

        header = f"[{i}] {chunk['chunk_type'].capitalize()}: {chunk['name']}"
        location = f"File: {chunk['relative_path']} (lines {chunk['line_start']}-{chunk['line_end']})"

        blocks.append(f"{header}\n{location}\n\n```\n{source_code}\n```")

    return "## Code Context\n" + "\n\n".join(blocks)