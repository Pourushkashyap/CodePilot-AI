# agents/parser_agent.py
from services.code_parser import parse_files
from state.state import CodePilotState


def parser_agent(state: CodePilotState) -> CodePilotState:
    if state.get("error"):
        return state

    try:
        scanned_files = state.get("scanned_files")

        if not scanned_files:
            raise ValueError("No scanned_files found — run Repository Agent first.")

        parse_result = parse_files(scanned_files)

        return {
            **state,
            "parsed_files": parse_result.parsed_files,
            "total_functions": parse_result.total_functions,
            "total_classes": parse_result.total_classes,
            "total_routes": parse_result.total_routes,
            "parsing_failed_files": parse_result.failed_files,
            "repository_parsed": True,
            "error": None,
        }

    except Exception as e:
        return {
            **state,
            "repository_parsed": False,
            "error": str(e),
        }