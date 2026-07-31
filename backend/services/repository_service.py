# services/repository_service.py
from pathlib import Path

from models.file_metadata import ProjectInfo, ScanResult
from services.project_identifier import identify_project
from services.repository_scanner import scan_repository


def ingest_repository(
    repository_path: Path,
    name_override: str | None = None,
) -> tuple[ProjectInfo, ScanResult]:
    project = identify_project(repository_path, name_override=name_override)
    scan_result = scan_repository(repository_path)
    return project, scan_result