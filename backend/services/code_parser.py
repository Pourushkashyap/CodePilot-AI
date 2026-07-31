# services/code_parser.py
from pathlib import Path

from models.file_metadata import FileMetadata
from models.parsed_metadata import ParsedFile, ParseResult
from parser.python_parser import parse_python_file
from parser.js_parser import parse_js_file

_JS_EXTENSIONS = {".js", ".jsx", ".ts", ".tsx"}


def parse_files(files: list[FileMetadata]) -> ParseResult:
    result = ParseResult()

    for file_meta in files:
        parsed = _parse_single_file(file_meta)

        if parsed is None:
            continue

        result.parsed_files.append(parsed)

        if parsed.parse_error:
            result.failed_files += 1
        else:
            result.total_functions += len(parsed.functions)
            result.total_classes += len(parsed.classes)
            result.total_routes += len(parsed.routes)

    return result


def _parse_single_file(file_meta: FileMetadata) -> ParsedFile | None:
    extension = file_meta.extension
    file_path = Path(file_meta.absolute_path)

    if extension == ".py":
        return parse_python_file(file_path, file_meta.file_id, file_meta.relative_path)

    if extension in _JS_EXTENSIONS:
        return parse_js_file(file_path, file_meta.file_id, file_meta.relative_path)

    return None  # not a language we parse yet (HTML, CSS, JSON, etc.)