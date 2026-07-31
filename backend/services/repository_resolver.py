# services/repository_resolver.py
import re
import shutil
import subprocess
import uuid
from pathlib import Path

from config import REPOSITORY_DIR


def is_remote_repository(source: str) -> bool:
    source = source.strip().lower()
    return source.startswith(("http://", "https://", "git@"))


def extract_repo_name(source: str) -> str | None:
    """
    Extract a human-readable repo name from a git URL.
    e.g. https://github.com/user/SilientSOS(.git) -> "SilientSOS"
    """
    if not is_remote_repository(source):
        return None

    cleaned = source.strip().rstrip("/")
    cleaned = re.sub(r"\.git$", "", cleaned)
    return cleaned.split("/")[-1] or None


def resolve_repository(source: str) -> Path:
    source = source.strip()

    if is_remote_repository(source):
        return _clone_repository(source)

    local_path = Path(source).expanduser().resolve()

    if not local_path.exists():
        raise FileNotFoundError(f"Path does not exist: {local_path}")

    if not local_path.is_dir():
        raise NotADirectoryError(f"{local_path} is not a directory.")

    return local_path


def _clone_repository(url: str) -> Path:
    REPOSITORY_DIR.mkdir(parents=True, exist_ok=True)

    destination = REPOSITORY_DIR / str(uuid.uuid4())

    try:
        subprocess.run(
            ["git", "clone", "--depth", "1", url, str(destination)],
            check=True,
            capture_output=True,
            text=True,
            timeout=300,
        )
    except subprocess.CalledProcessError as error:
        raise RuntimeError(f"Failed to clone repository: {error.stderr.strip()}")
    except subprocess.TimeoutExpired:
        raise RuntimeError("Repository clone timed out.")

    git_dir = destination / ".git"
    if git_dir.exists():
        shutil.rmtree(git_dir, ignore_errors=True)

    return destination