# services/source_reader.py
from pathlib import Path

_MAX_SNIPPET_LINES = 80  # cap to keep chunks reasonably sized


def read_source_snippet(
    repository_path: Path,
    relative_path: str,
    line_start: int,
    line_end: int,
) -> str:
    """
    Reads the actual source code between line_start and line_end (inclusive).
    Truncates very long functions/classes to keep embeddings and LLM context manageable.
    """
    file_path = repository_path / relative_path

    try:
        lines = file_path.read_text(encoding="utf-8", errors="ignore").splitlines()
    except Exception:
        return "(source unavailable)"

    # line_start/line_end are 1-indexed from Tree-sitter
    start_idx = max(line_start - 1, 0)
    end_idx = min(line_end, len(lines))

    snippet_lines = lines[start_idx:end_idx]

    truncated = False
    if len(snippet_lines) > _MAX_SNIPPET_LINES:
        snippet_lines = snippet_lines[:_MAX_SNIPPET_LINES]
        truncated = True

    snippet = "\n".join(snippet_lines)

    if truncated:
        snippet += "\n... (truncated, function continues beyond this point)"

    return snippet