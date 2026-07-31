# services/parsers/js_parser.py
from pathlib import Path

from tree_sitter_language_pack import get_parser

from models.parsed_metadata import ClassInfo, FunctionInfo, ImportInfo, ParsedFile, RouteInfo

_HTTP_METHODS = {"get", "post", "put", "delete", "patch", "options", "all"}

_parsers = {
    ".js": get_parser("javascript"),
    ".jsx": get_parser("javascript"),
    ".ts": get_parser("typescript"),
    ".tsx": get_parser("tsx"),
}


def parse_js_file(file_path: Path, file_id: str, relative_path: str) -> ParsedFile:
    extension = file_path.suffix.lower()
    language_label = "TypeScript" if extension in (".ts", ".tsx") else "JavaScript"

    result = ParsedFile(file_id=file_id, relative_path=relative_path, language=language_label)

    parser = _parsers.get(extension)
    if parser is None:
        result.parse_error = f"Unsupported extension: {extension}"
        return result

    try:
        source = file_path.read_bytes()
        tree = parser.parse(source)
        _walk(tree.root_node, source, result)
    except Exception as e:
        result.parse_error = str(e)

    return result


def _text(node, source: bytes) -> str:
    return source[node.start_byte:node.end_byte].decode("utf-8", errors="ignore")


def _walk(node, source: bytes, result: ParsedFile):
    for child in node.children:

        if child.type == "import_statement":
            _handle_import(child, source, result)

        elif child.type in ("function_declaration",):
            result.functions.append(_extract_named_function(child, source))

        elif child.type == "lexical_declaration":
            # covers: const foo = () => {} / const foo = function() {}
            _handle_arrow_or_function_var(child, source, result)

        elif child.type == "class_declaration":
            result.classes.append(_extract_class(child, source))

        elif child.type == "expression_statement":
            _handle_possible_route(child, source, result)

        elif child.type == "call_expression":
            _handle_possible_route(child, source, result)

        _walk(child, source, result)


def _extract_named_function(node, source: bytes) -> FunctionInfo:
    name_node = node.child_by_field_name("name")
    params_node = node.child_by_field_name("parameters")

    name = _text(name_node, source) if name_node else "anonymous"
    parameters = _extract_params(params_node, source) if params_node else []
    is_async = any(c.type == "async" for c in node.children)

    return FunctionInfo(
        name=name,
        line_start=node.start_point[0] + 1,
        line_end=node.end_point[0] + 1,
        parameters=parameters,
        is_async=is_async,
    )


def _extract_params(params_node, source: bytes) -> list[str]:
    parameters = []
    for p in params_node.children:
        if p.type in ("identifier", "required_parameter", "optional_parameter"):
            parameters.append(_text(p, source))
    return parameters


def _handle_arrow_or_function_var(node, source: bytes, result: ParsedFile):
    for declarator in node.children:
        if declarator.type != "variable_declarator":
            continue

        name_node = declarator.child_by_field_name("name")
        value_node = declarator.child_by_field_name("value")

        if value_node and value_node.type in ("arrow_function", "function"):
            name = _text(name_node, source) if name_node else "anonymous"
            params_node = value_node.child_by_field_name("parameters")
            parameters = _extract_params(params_node, source) if params_node else []
            is_async = any(c.type == "async" for c in value_node.children)

            result.functions.append(
                FunctionInfo(
                    name=name,
                    line_start=node.start_point[0] + 1,
                    line_end=value_node.end_point[0] + 1,
                    parameters=parameters,
                    is_async=is_async,
                )
            )


def _extract_class(node, source: bytes) -> ClassInfo:
    name_node = node.child_by_field_name("name")
    name = _text(name_node, source) if name_node else "anonymous"

    methods = []
    body = node.child_by_field_name("body")
    if body:
        for member in body.children:
            if member.type == "method_definition":
                m_name_node = member.child_by_field_name("name")
                if m_name_node:
                    methods.append(_text(m_name_node, source))

    return ClassInfo(
        name=name,
        line_start=node.start_point[0] + 1,
        line_end=node.end_point[0] + 1,
        methods=methods,
    )


def _handle_import(node, source: bytes, result: ParsedFile):
    module = None
    names = []

    for child in node.children:
        if child.type == "string":
            module = _text(child, source).strip("'\"")
        elif child.type == "import_clause":
            names.append(_text(child, source))

    if module:
        result.imports.append(
            ImportInfo(module=module, imported_names=names, line=node.start_point[0] + 1)
        )


def _handle_possible_route(node, source: bytes, result: ParsedFile):
    """
    Detects Express-style routes: app.get("/path", ...) / router.post("/path", ...)
    """
    call_node = node
    if node.type == "expression_statement" and node.children:
        call_node = node.children[0]

    if call_node.type != "call_expression":
        return

    function_node = call_node.child_by_field_name("function")
    if function_node is None or function_node.type != "member_expression":
        return

    property_node = function_node.child_by_field_name("property")
    if property_node is None:
        return

    method = _text(property_node, source).lower()
    if method not in _HTTP_METHODS:
        return

    args_node = call_node.child_by_field_name("arguments")
    if args_node is None or len(args_node.children) < 2:
        return

    # First real argument (skip parens/commas) should be the path string
    for arg in args_node.children:
        if arg.type == "string":
            path = _text(arg, source).strip("'\"")
            result.routes.append(
                RouteInfo(method=method.upper(), path=path, line=call_node.start_point[0] + 1)
            )
            break