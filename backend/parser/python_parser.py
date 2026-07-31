# services/parsers/python_parser.py
from pathlib import Path

from tree_sitter_language_pack import get_parser

from models.parsed_metadata import ClassInfo, FunctionInfo, ImportInfo, ParsedFile
from models.parsed_metadata import ClassInfo, FunctionInfo, ImportInfo, ParsedFile, RouteInfo

_ROUTE_DECORATOR_METHODS = {
    "route": None,  # Flask: @app.route("/x", methods=["POST"]) - method comes from methods= kwarg
    "get": "GET",
    "post": "POST",
    "put": "PUT",
    "delete": "DELETE",
    "patch": "PATCH",
}
_parser = get_parser("python")


def parse_python_file(file_path: Path, file_id: str, relative_path: str) -> ParsedFile:
    result = ParsedFile(file_id=file_id, relative_path=relative_path, language="Python")

    try:
        source = file_path.read_bytes()
        tree = _parser.parse(source)
        root = tree.root_node

        _walk(root, source, result)

    except Exception as e:
        result.parse_error = str(e)

    return result


def _walk(node, source: bytes, result: ParsedFile, class_context: str | None = None):
    for child in node.children:

        if child.type == "import_statement":
            _handle_import(child, source, result)

        elif child.type == "import_from_statement":
            _handle_import_from(child, source, result)

        elif child.type == "decorated_definition":
            _handle_decorated(child, source, result, class_context)
            continue  # already handled inner function/class below

        elif child.type == "function_definition":
            func = _extract_function(child, source)
            result.functions.append(func)
            if class_context:
                for cls in result.classes:
                    if cls.name == class_context:
                        cls.methods.append(func.name)

        elif child.type == "class_definition":
            cls_info = _extract_class(child, source)
            result.classes.append(cls_info)
            body = child.child_by_field_name("body")
            if body:
                _walk(body, source, result, class_context=cls_info.name)
            continue

        _walk(child, source, result, class_context)


def _handle_decorated(node, source: bytes, result: ParsedFile, class_context: str | None):
    """
    Handles @app.route(...), @app.get(...), @router.post(...) etc.
    A decorated_definition node contains one or more `decorator` children
    followed by the actual function_definition/class_definition.
    """
    decorators = [c for c in node.children if c.type == "decorator"]
    inner = next(
        (c for c in node.children if c.type in ("function_definition", "class_definition")),
        None,
    )

    if inner is None:
        return

    for decorator in decorators:
        route = _extract_route_from_decorator(decorator, source)
        if route:
            result.routes.append(route)

    if inner.type == "function_definition":
        func = _extract_function(inner, source)
        result.functions.append(func)
        if class_context:
            for cls in result.classes:
                if cls.name == class_context:
                    cls.methods.append(func.name)

    elif inner.type == "class_definition":
        cls_info = _extract_class(inner, source)
        result.classes.append(cls_info)
        body = inner.child_by_field_name("body")
        if body:
            _walk(body, source, result, class_context=cls_info.name)


def _extract_route_from_decorator(decorator_node, source: bytes) -> RouteInfo | None:
    # decorator_node children: '@', then a call (or plain attribute)
    call_node = next((c for c in decorator_node.children if c.type == "call"), None)
    if call_node is None:
        return None

    function_node = call_node.child_by_field_name("function")
    if function_node is None or function_node.type != "attribute":
        return None

    attr_node = function_node.child_by_field_name("attribute")
    if attr_node is None:
        return None

    method_name = _text(attr_node, source).lower()
    if method_name not in _ROUTE_DECORATOR_METHODS:
        return None

    args_node = call_node.child_by_field_name("arguments")
    if args_node is None:
        return None

    path = None
    http_method = _ROUTE_DECORATOR_METHODS[method_name]

    for arg in args_node.children:
        if arg.type == "string" and path is None:
            path = _text(arg, source).strip("'\"")
        elif arg.type == "keyword_argument":
            kw_name_node = arg.child_by_field_name("name")
            kw_value_node = arg.child_by_field_name("value")
            if kw_name_node and _text(kw_name_node, source) == "methods" and kw_value_node:
                # methods=["POST"] or methods=["GET", "POST"] -> take first for simplicity
                methods_text = _text(kw_value_node, source)
                for m in ("GET", "POST", "PUT", "DELETE", "PATCH"):
                    if m in methods_text.upper():
                        http_method = m
                        break

    if path is None:
        return None

    if http_method is None:
        http_method = "GET"  # Flask default when no methods= specified

    return RouteInfo(method=http_method, path=path, line=decorator_node.start_point[0] + 1)


def _text(node, source: bytes) -> str:
    return source[node.start_byte:node.end_byte].decode("utf-8", errors="ignore")


def _extract_function(node, source: bytes) -> FunctionInfo:
    name_node = node.child_by_field_name("name")
    params_node = node.child_by_field_name("parameters")

    name = _text(name_node, source) if name_node else "anonymous"

    parameters = []
    if params_node:
        for p in params_node.children:
            if p.type in ("identifier", "typed_parameter", "default_parameter"):
                parameters.append(_text(p, source))

    is_async = any(c.type == "async" for c in node.children)

    return FunctionInfo(
        name=name,
        line_start=node.start_point[0] + 1,
        line_end=node.end_point[0] + 1,
        parameters=parameters,
        is_async=is_async,
    )


def _extract_class(node, source: bytes) -> ClassInfo:
    name_node = node.child_by_field_name("name")
    name = _text(name_node, source) if name_node else "anonymous"

    return ClassInfo(
        name=name,
        line_start=node.start_point[0] + 1,
        line_end=node.end_point[0] + 1,
    )


def _handle_import(node, source: bytes, result: ParsedFile):
    text = _text(node, source)
    modules = text.replace("import", "", 1).strip()
    for module in modules.split(","):
        result.imports.append(
            ImportInfo(module=module.strip(), line=node.start_point[0] + 1)
        )


def _handle_import_from(node, source: bytes, result: ParsedFile):
    module_node = node.child_by_field_name("module_name")
    module = _text(module_node, source) if module_node else "unknown"

    names = []
    for child in node.children:
        if child.type == "dotted_name" and child != module_node:
            names.append(_text(child, source))
        elif child.type == "aliased_import":
            name_node = child.child_by_field_name("name")
            if name_node:
                names.append(_text(name_node, source))

    result.imports.append(
        ImportInfo(module=module, imported_names=names, line=node.start_point[0] + 1)
    )