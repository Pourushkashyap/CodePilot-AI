# test/test_parser_agent.py
from pathlib import Path

from services.repository_service import ingest_repository
from services.code_parser import parse_files


def main():
    repository_path = Path(r"D:\Interview agent")

    project, scan = ingest_repository(repository_path)
    parse_result = parse_files(scan.files)

    print("========== PARSE SUMMARY ==========")
    print("Total Functions :", parse_result.total_functions)
    print("Total Classes   :", parse_result.total_classes)
    print("Total Routes    :", parse_result.total_routes)
    print("Failed Files    :", parse_result.failed_files)

    print("\n========== SAMPLE PARSED FILES ==========")
    for parsed in parse_result.parsed_files:
        print(f"\n--- {parsed.relative_path} ({parsed.language}) ---")
        if parsed.parse_error:
            print("  ERROR:", parsed.parse_error)
            continue
        print("  Functions:", [f.name for f in parsed.functions])
        print("  Classes  :", [c.name for c in parsed.classes])
        print("  Routes   :", [(r.method, r.path) for r in parsed.routes])
        print("  Imports  :", [i.module for i in parsed.imports][:5])


if __name__ == "__main__":
    main()