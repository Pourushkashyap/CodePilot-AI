from pathlib import Path
from config import IGNORE_EXTENSIONS, IGNORED_FOLDERS


def ignore_folder(folder_name: str) -> bool:
    return folder_name.lower() in {
        folder.lower()
        for folder in IGNORED_FOLDERS
    }


def ignore_file(file_path: Path) -> bool:
    return file_path.suffix.lower() in IGNORE_EXTENSIONS