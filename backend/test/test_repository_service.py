from pathlib import Path

from services.repository_service import ingest_repository
from services.repository_resolver import resolve_repository, extract_repo_name


def main():
    source = "https://github.com/Pourushkashyap/Self-healing-Debugger"

    print("Resolving source:", source)

    repository_path = resolve_repository(source)
    repo_name = extract_repo_name(source)

    print("Resolved to local path:", repository_path)
    print("Extracted repo name   :", repo_name)

    project, scan = ingest_repository(repository_path, name_override=repo_name)

    print("\n========== PROJECT ==========")
    print(project)
    # ... rest unchanged

    print("\n========== SUMMARY ==========")
    print("Project Name :", project.project_name)
    print("Project Type :", project.project_type)
    print("Languages    :", scan.languages)
    print("Frameworks   :", scan.frameworks)
    print("Total Files  :", scan.total_files)
    print("Total Folder :", scan.total_folders)

    print("\n========== FIRST 5 FILES ==========")

    for file in scan.files[:5]:
        print(file)


if __name__ == "__main__":
    main()