# services/dependency_resolver.py
from models.dependency_metadata import DependencyEdge, DependencyGraphResult
from models.parsed_metadata import ParsedFile


def build_dependency_graph(parsed_files: list[ParsedFile]) -> DependencyGraphResult:
    result = DependencyGraphResult()
    path_lookup = _build_path_lookup(parsed_files)

    for parsed in parsed_files:
        if parsed.parse_error:
            continue

        for imp in parsed.imports:
            resolved = _resolve_import(imp.module, path_lookup)

            if resolved is None:
                result.unresolved_imports += 1
                continue

            if resolved == parsed.relative_path:
                continue

            result.edges.append(
                DependencyEdge(
                    source_file=parsed.relative_path,
                    target_file=resolved,
                    imported_names=imp.imported_names,
                )
            )

    return result


def _build_path_lookup(parsed_files: list[ParsedFile]) -> dict[str, str]:
    lookup = {}

    for parsed in parsed_files:
        path = parsed.relative_path.replace("\\", "/")
        no_ext = path.rsplit(".", 1)[0]

        dotted = no_ext.replace("/", ".")
        lookup[dotted] = parsed.relative_path
        lookup[no_ext] = parsed.relative_path

        filename = no_ext.split("/")[-1]
        lookup.setdefault(filename, parsed.relative_path)

    return lookup


def _resolve_import(module: str, path_lookup: dict[str, str]) -> str | None:
    cleaned = module.strip().lstrip("./")

    if cleaned in path_lookup:
        return path_lookup[cleaned]

    last_segment = cleaned.split("/")[-1].split(".")[-1]
    if last_segment in path_lookup:
        return path_lookup[last_segment]

    return None