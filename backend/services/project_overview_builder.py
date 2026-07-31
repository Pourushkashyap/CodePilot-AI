from collections import defaultdict
from pathlib import Path

from config import DATABASE_PATH
from services.chunk_store import load_chunks_by_project

_TYPE_LABELS = {
    "function": "Functions",
    "class": "Classes",
    "route": "Routes",
}


def build_project_overview_context(
    project_name: str,
    project_type: str,
    languages: list[str],
    frameworks: list[str],
    total_files: int,
    total_folders: int,
    project_id: str,
) -> str:
    all_chunks = load_chunks_by_project(DATABASE_PATH, project_id)

    sections = [
        _build_project_section(project_name, project_type, languages, frameworks, total_files, total_folders)
    ]

    if not all_chunks:
        sections.append("## Code Structure\n(No parsed code chunks available for this project.)")
        return "\n\n".join(sections)

    sections.append(_build_folder_structure_section(all_chunks))
    sections.append(_build_full_structure_section(all_chunks))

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


def _build_folder_structure_section(chunks) -> str:
    folder_files = defaultdict(set)

    for chunk in chunks:
        parts = Path(chunk.relative_path).parts
        top_folder = parts[0] if len(parts) > 1 else "(root)"
        folder_files[top_folder].add(chunk.relative_path)

    lines = [f"- {folder}/ ({len(files)} files with parsed code)" for folder, files in sorted(folder_files.items())]

    return "## Folder Structure\n" + "\n".join(lines)


def _build_full_structure_section(chunks) -> str:
    by_file = defaultdict(lambda: defaultdict(list))

    for chunk in chunks:
        label = _TYPE_LABELS.get(chunk.chunk_type, chunk.chunk_type)
        by_file[chunk.relative_path][label].append(chunk.name)

    lines = []
    for file_path, groups in sorted(by_file.items()):
        lines.append(f"\n### {file_path}")
        for label in ("Functions", "Classes", "Routes"):
            if label in groups:
                lines.append(f"{label}: {', '.join(groups[label])}")

    return "## Full Code Structure\n" + "\n".join(lines)