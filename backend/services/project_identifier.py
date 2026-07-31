# services/project_identifier.py
import json
import uuid
from pathlib import Path

from models.file_metadata import ProjectInfo

_COMMON_SUBDIRS = ("backend", "server", "api", "frontend", "client", "web", "app")

# Extensions that count as "this folder has real code in language X"
# even without a manifest file present.
_LANGUAGE_MARKERS = {
    ".py": "Python",
    ".go": "Go",
    ".rs": "Rust",
    ".java": "Java",
}


def identify_project(
    repository_path: Path,
    name_override: str | None = None,
) -> ProjectInfo:
    project_name = name_override or _detect_project_name(repository_path)
    project_type = _detect_project_type(repository_path)

    return ProjectInfo(
        project_id=str(uuid.uuid4()),
        project_name=project_name,
        project_type=project_type,
    )


def _detect_project_name(repository_path: Path) -> str:
    package_json = repository_path / "package.json"
    if package_json.exists():
        try:
            with package_json.open("r", encoding="utf-8") as file:
                package = json.load(file)
            name = package.get("name")
            if name:
                return name
        except Exception:
            pass

    for toml_name in ("pyproject.toml", "Cargo.toml"):
        toml_path = repository_path / toml_name
        if toml_path.exists():
            name = _read_name_from_toml(toml_path)
            if name:
                return name

    return repository_path.name


def _read_name_from_toml(file_path: Path) -> str | None:
    try:
        for line in file_path.read_text(encoding="utf-8", errors="ignore").splitlines():
            line = line.strip()
            if line.startswith("name"):
                return line.split("=", 1)[1].strip().strip('"').strip("'")
    except Exception:
        pass
    return None


# services/project_identifier.py

def _detect_stack_marker(folder: Path) -> str | None:
    package_json = folder / "package.json"

    if package_json.exists():
        # Check if it's actually a React Native / Expo app, not generic Node.js
        mobile_stack = _detect_mobile_stack(package_json)
        if mobile_stack:
            return mobile_stack
        return "Node.js"

    if (folder / "requirements.txt").exists():
        return "Python"
    if (folder / "pyproject.toml").exists():
        return "Python"
    if (folder / "Cargo.toml").exists():
        return "Rust"
    if (folder / "go.mod").exists():
        return "Go"
    if (folder / "pom.xml").exists():
        return "Java"
    if (folder / "build.gradle").exists():
        return "Gradle"
    if any(folder.glob("*.csproj")):
        return ".NET"
    return None


def _detect_mobile_stack(package_json_path: Path) -> str | None:
    """
    Distinguish React Native/Expo mobile apps from generic web React,
    by checking package.json dependencies.
    """
    import json

    try:
        package = json.loads(package_json_path.read_text(encoding="utf-8"))
        deps = {}
        deps.update(package.get("dependencies", {}))
        deps.update(package.get("devDependencies", {}))

        if "expo" in deps:
            return "Mobile (Expo)"
        if "react-native" in deps:
            return "Mobile (React Native)"
    except Exception:
        pass

    return None


def _detect_stack_by_content(folder: Path) -> str | None:
    """
    Fallback: no manifest file present, but check if the folder
    contains a meaningful number of source files in a known language.
    Guards against false positives from a single stray .py script.
    """
    for extension, language in _LANGUAGE_MARKERS.items():
        matches = list(folder.rglob(f"*{extension}"))
        if len(matches) >= 2:  # more than one file = likely a real module, not a fluke
            return language
    return None


def _detect_project_type(repository_path: Path) -> str:
    stacks: set[str] = set()

    root_stack = _detect_stack_marker(repository_path)
    if root_stack:
        stacks.add(root_stack)

    checked_dirs: list[Path] = []

    for subdir_name in _COMMON_SUBDIRS:
        subdir = repository_path / subdir_name
        if subdir.is_dir():
            checked_dirs.append(subdir)
            stack = _detect_stack_marker(subdir) or _detect_stack_by_content(subdir)
            if stack:
                stacks.add(stack)

    # Fallback: scan any direct child folder not already checked
    try:
        for child in repository_path.iterdir():
            if child.is_dir() and not child.name.startswith(".") and child not in checked_dirs:
                stack = _detect_stack_marker(child) or _detect_stack_by_content(child)
                if stack:
                    stacks.add(stack)
    except Exception:
        pass

    if not stacks:
        return "Unknown"

    if len(stacks) == 1:
        return stacks.pop()

    return "Full-stack (" + " + ".join(sorted(stacks)) + ")"