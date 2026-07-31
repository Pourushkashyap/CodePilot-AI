# backend/config.py

from pathlib import Path

import os

JWT_SECRET = os.environ.get("JWT_SECRET", "change-this-in-production-please")
JWT_ALGORITHM = "HS256"
JWT_EXPIRE_MINUTES = 60 * 24 * 7


BASE_DIR = Path(__file__).resolve().parent

REPOSITORY_DIR = BASE_DIR / "repositories"

DATABASE_PATH = BASE_DIR / "database" / "codepilot.db"




IGNORED_FOLDERS = {
    ".git",
    "__pycache__",
    "node_modules",
    ".next",
    "dist",
    "build",

    # Python
    "venv",
    ".venv",
    "env",
    ".env",
    "intenv",      # <-- Add this
    "ENV",

    ".idea",
    ".vscode",
    ".pytest_cache",
    ".mypy_cache",
    ".ruff_cache",
    ".tox",
    "coverage",
}


# ==========================
# Ignore File Extensions
# ==========================

IGNORE_EXTENSIONS = {
    ".png",
    ".jpg",
    ".jpeg",
    ".gif",
    ".bmp",
    ".webp",
    ".ico",
    ".svg",

    ".pdf",
    ".zip",
    ".rar",
    ".7z",
    ".tar",
    ".gz",

    ".exe",
    ".dll",
    ".so",
    ".dylib",

    ".pyc",
    ".class",

    ".mp3",
    ".mp4",
    ".mov",
    ".avi",

    ".woff",
    ".woff2",
    ".ttf",
    ".eot",
}


# ==========================
# Supported Languages
# ==========================

LANGUAGE_MAPPING = {
    ".py": "Python",

    ".js": "JavaScript",
    ".jsx": "JavaScript",

    ".ts": "TypeScript",
    ".tsx": "TypeScript",

    ".java": "Java",

    ".c": "C",
    ".cpp": "C++",
    ".cc": "C++",
    ".cxx": "C++",

    ".cs": "C#",
    ".go": "Go",
    ".rs": "Rust",
    ".php": "PHP",
    ".rb": "Ruby",
    ".kt": "Kotlin",
    ".swift": "Swift",

    ".html": "HTML",
    ".css": "CSS",
    ".scss": "SCSS",

    ".sql": "SQL",

    ".json": "JSON",
    ".xml": "XML",
    ".yaml": "YAML",
    ".yml": "YAML",

    ".md": "Markdown",

    ".sh": "Shell",
}


