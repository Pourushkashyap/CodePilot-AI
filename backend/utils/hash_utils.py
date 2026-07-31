import hashlib
from pathlib import Path


def calculate_checksum(file_path: Path) -> str:
    """
    Calculate the SHA-256 checksum of a file.
    """

    sha256 = hashlib.sha256()

    with file_path.open("rb") as file:

        while chunk := file.read(8192):
            sha256.update(chunk)

    return sha256.hexdigest()