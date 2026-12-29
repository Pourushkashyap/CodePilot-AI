import re
import shutil
import stat
import subprocess
import time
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


def _handle_remove_error(func, path, exc_info):
    """Make read-only/locked Git files removable and retry the operation."""
    try:
        os_chmod = Path(path).stat().st_mode
        Path(path).chmod(os_chmod | stat.S_IWRITE)
    except OSError:
        pass
    try:
        func(path)
    except OSError:
        # Let the bounded retry loop in _remove_tree try again.
        raise


def _remove_tree(path: Path) -> bool:
    """Best-effort recursive delete with bounded retries.

    Git pack files are read-only and files can be transiently locked on
    Windows (antivirus/indexer), so chmod-and-retry a few times before
    giving up. Returns True if the tree is gone.
    """
    if not path.exists():
        return True

    for attempt in range(5):
        try:
            shutil.rmtree(path, onexc=_handle_remove_error)
            return not path.exists()
        except OSError:
            if attempt < 4:
                time.sleep(0.2 * (attempt + 1))

    return not path.exists()


def _git_error_message(phase: str, url: str, error: subprocess.CalledProcessError) -> str:
    stderr = (error.stderr or "").strip()
    tail = "\n".join([line for line in stderr.splitlines() if line.strip()][-3:])
    detail = f": {tail}" if tail else ""
    return (
        f"Repository {phase} failed (git exit {error.returncode}) "
        f"for {url}{detail}"
    )


def _run_git_phase(phase: str, url: str, command: list[str]) -> None:
    try:
        subprocess.run(
            command,
            check=True,
            capture_output=True,
            text=True,
            timeout=300,
        )
    except subprocess.CalledProcessError as error:
        raise RuntimeError(_git_error_message(phase, url, error)) from error
    except subprocess.TimeoutExpired as error:
        raise RuntimeError(
            f"Repository {phase} timed out after 300s for {url}."
        ) from error


def _clone_repository(url: str) -> Path:
    REPOSITORY_DIR.mkdir(parents=True, exist_ok=True)

    # A failed checkout is retried once, always into a fresh destination.
    # Only destinations created by this function are ever removed, so
    # existing valid clones are never touched.
    for attempt in range(2):
        destination = REPOSITORY_DIR / str(uuid.uuid4())
        phase = "clone"

        try:
            _run_git_phase(
                phase,
                url,
                [
                    "git",
                    "-c", "core.longpaths=true",
                    "clone",
                    "--depth", "1",
                    "--no-checkout",
                    url,
                    str(destination),
                ],
            )

            phase = "checkout"
            _run_git_phase(
                phase,
                url,
                [
                    "git",
                    "-C", str(destination),
                    "-c", "core.longpaths=true",
                    "checkout", "-f", "HEAD",
                ],
            )
        except RuntimeError:
            _remove_tree(destination)
            if phase == "checkout" and attempt == 0:
                continue
            raise

        # Success: drop VCS metadata so ingestion only sees source files.
        git_dir = destination / ".git"
        if git_dir.exists() and not _remove_tree(git_dir):
            print(f"Warning: could not fully remove {git_dir}; continuing.")

        return destination

    raise RuntimeError(f"Repository clone failed for {url}.")  # pragma: no cover
