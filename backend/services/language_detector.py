from pathlib import Path

from config import LANGUAGE_MAPPING


def detect_language(file_path: Path) -> str:
    """
    Detect the programming language of a file
    based on its extension.
    """

    extension = file_path.suffix.lower()

    return LANGUAGE_MAPPING.get(
        extension,
        "Unknown",
    )