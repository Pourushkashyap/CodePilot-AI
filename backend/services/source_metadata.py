from collections.abc import Mapping


def normalize_sources(sources) -> list[dict]:
    """Return source records with stable fields while preserving extra metadata."""
    if not isinstance(sources, list):
        return []

    normalized = []
    for source in sources:
        if not isinstance(source, Mapping):
            continue

        line_start = source.get("line_start", source.get("line"))
        line_end = source.get("line_end", source.get("line"))
        normalized.append(
            {
                **source,
                "file": source.get("file", source.get("relative_path")),
                "name": source.get("name"),
                "type": source.get("type", source.get("chunk_type")),
                "line_start": line_start,
                "line_end": line_end,
            }
        )

    return normalized


def sources_from_chunks(chunks) -> list[dict]:
    if not isinstance(chunks, list):
        return []

    return normalize_sources(
        [
            {
                "file": chunk.get("relative_path", chunk.get("file")),
                "name": chunk.get("name"),
                "type": chunk.get("chunk_type", chunk.get("type")),
                "line_start": chunk.get("line_start"),
                "line_end": chunk.get("line_end"),
            }
            for chunk in chunks
            if isinstance(chunk, Mapping)
        ]
    )


def sources_for_result(result: Mapping) -> list[dict]:
    if result.get("cache_hit"):
        return normalize_sources(result.get("sources", []))
    return sources_from_chunks(result.get("retrieved_chunks", []))


def sources_for_cache_save(state: Mapping) -> list[dict]:
    sources = normalize_sources(state.get("sources", []))
    if sources:
        return sources
    return sources_from_chunks(state.get("retrieved_chunks", []))
