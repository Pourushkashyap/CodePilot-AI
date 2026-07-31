import os
import uuid
from pathlib import Path
from typing import Iterator
import logging
from models.file_metadata import (
    FileMetadata,
    ScanResult,
)
from utils.hash_utils import calculate_checksum
from services.ignore_rules import (
    ignore_folder,
    ignore_file,
)

from services.language_detector import detect_language
from services.framework_detector import detect_frameworks
import hashlib
logger = logging.getLogger(__name__)

def scan_repository(
    repository_path: Path,
) -> ScanResult:
    """
    Scan a repository and collect metadata
    for every supported source file.
    """

    _validate_repository(repository_path)

    result = ScanResult()

    files, folder_count = _walk_repository(repository_path)

    result.total_folders = folder_count

    for file_path in files:
        metadata = _process_file(
            file_path=file_path,
            repository_path=repository_path,
        )

        if metadata is None:
            continue

        result.files.append(metadata)

        result.languages.add(metadata.language)

        result.total_files += 1

    result.frameworks = detect_frameworks(repository_path)

    

    return result


def _validate_repository(
    repository_path: Path,
) -> None:
    """
    Validate the repository path.
    """

    if not repository_path.exists():
        raise FileNotFoundError(
            f"Repository does not exist: {repository_path}"
        )

    if not repository_path.is_dir():
        raise NotADirectoryError(
            f"{repository_path} is not a directory."
        )


def _walk_repository(
    repository_path: Path,
) -> tuple[list[Path], int]:
    """
    Walk through the repository recursively.
    """

    files_to_scan: list[Path] = []
    folder_count = 0

    for root, dirs, files in os.walk(repository_path):

        dirs[:] = [
            directory
            for directory in dirs
            if not ignore_folder(directory)
        ]

        folder_count += len(dirs)

        for filename in files:

            file_path = Path(root) / filename

            if ignore_file(file_path):
                continue

            if not file_path.is_file():
                continue

            files_to_scan.append(file_path)

    return files_to_scan, folder_count

def _process_file(
    file_path: Path,
    repository_path: Path,
) -> FileMetadata | None:

    try:

        stat = file_path.stat()

        if stat.st_size > 5 * 1024 * 1024:
            return None

        language = detect_language(file_path)

        if language == "Unknown":
            return None

        return FileMetadata(
            file_id=str(uuid.uuid4()),
            absolute_path=str(file_path.resolve()),
            relative_path=str(
                file_path.relative_to(repository_path)
            ),
            file_name=file_path.name,
            extension=file_path.suffix.lower(),
            language=language,
            size=stat.st_size,
            checksum=calculate_checksum(file_path),
            last_modified=stat.st_mtime,
        )

    except Exception:

        logger.exception(
            "Error processing %s",
            file_path,
        )

        return None