import json
import os
import re
from pathlib import Path

from config import IGNORED_FOLDERS

FRAMEWORK_MAPPING = {
    # ==========================
    # Python Web
    # ==========================
    "flask": "Flask",
    "fastapi": "FastAPI",
    "django": "Django",
    "starlette": "Starlette",
    "uvicorn": "Uvicorn",

    # ==========================
    # AI / LLM
    # ==========================
    "langchain": "LangChain",
    "langgraph": "LangGraph",
    "langsmith": "LangSmith",
    "llama-index": "LlamaIndex",
    "crewai": "CrewAI",
    "autogen": "AutoGen",
    "openai": "OpenAI",
    "anthropic": "Anthropic",
    "groq": "Groq",
    "google-generativeai": "Google Gemini",
    "google-genai": "Google Gemini",

    # Vector DB
    "chromadb": "ChromaDB",
    "faiss-cpu": "FAISS",
    "pinecone-client": "Pinecone",
    "qdrant-client": "Qdrant",
    "weaviate-client": "Weaviate",

    # Data Science
    "numpy": "NumPy",
    "pandas": "Pandas",
    "scikit-learn": "Scikit-learn",
    "tensorflow": "TensorFlow",
    "torch": "PyTorch",

    # Frontend
    "react": "React",
    "next": "Next.js",
    "vue": "Vue",
    "@angular/core": "Angular",
    "@nestjs/core": "NestJS",
    "express": "Express",

    # Styling
    "tailwindcss": "Tailwind CSS",
    "bootstrap": "Bootstrap",

    # Database
    "mongoose": "MongoDB",
    "prisma": "Prisma",
    "sequelize": "Sequelize",
    "typeorm": "TypeORM",
    
    # In FRAMEWORK_MAPPING, add these entries:
    "react-native": "React Native",
    "expo": "Expo",
    "expo-router": "Expo",
    "@react-navigation/native": "React Navigation",
}

_IGNORED = {f.lower() for f in IGNORED_FOLDERS}

def _iter_files(repository_path: Path, filenames: set[str] | None = None, extensions: set[str] | None = None):
    """
    Walk the repo respecting IGNORED_FOLDERS, yielding only matching files.
    """
    for root, dirs, files in os.walk(repository_path):
        dirs[:] = [d for d in dirs if d.lower() not in _IGNORED]

        for filename in files:
            if filenames and filename.lower() not in filenames:
                continue
            file_path = Path(root) / filename
            if extensions and file_path.suffix.lower() not in extensions:
                continue
            yield file_path



def detect_frameworks(repository_path: Path) -> set[str]:
    frameworks: set[str] = set()

    _detect_package_json(repository_path, frameworks)
    _detect_requirements(repository_path, frameworks)
    _detect_pyproject(repository_path, frameworks)
    _detect_python_imports(repository_path, frameworks)
    _detect_js_imports(repository_path, frameworks)

    return frameworks


def _detect_package_json(repository_path, frameworks):
    for package_json in _iter_files(repository_path, filenames={"package.json"}):
        try:
            package = json.loads(package_json.read_text(encoding="utf-8"))
            dependencies = {}
            dependencies.update(package.get("dependencies", {}))
            dependencies.update(package.get("devDependencies", {}))
            dependencies.update(package.get("peerDependencies", {}))
            dependencies.update(package.get("optionalDependencies", {}))

            for dependency in dependencies:
                framework = FRAMEWORK_MAPPING.get(dependency.lower())
                if framework:
                    frameworks.add(framework)
        except Exception:
            continue

def _detect_requirements(repository_path, frameworks):
    for requirements in _iter_files(repository_path, filenames={"requirements.txt"}):
        try:
            content = requirements.read_text(encoding="utf-8", errors="ignore").lower()
            for package, framework in FRAMEWORK_MAPPING.items():
                if package in content:
                    frameworks.add(framework)
        except Exception:
            continue
        
        

def _detect_pyproject(repository_path, frameworks):
    for pyproject in _iter_files(repository_path, filenames={"pyproject.toml"}):
        try:
            content = pyproject.read_text(encoding="utf-8", errors="ignore").lower()
            for package, framework in FRAMEWORK_MAPPING.items():
                if package in content:
                    frameworks.add(framework)
        except Exception:
            continue





def _detect_python_imports(repository_path, frameworks):
    pattern = re.compile(r"(?:from|import)\s+([a-zA-Z0-9_\-.]+)")

    for py_file in _iter_files(repository_path, extensions={".py"}):
        try:
            content = py_file.read_text(encoding="utf-8", errors="ignore")
            for module in pattern.findall(content):
                root = module.split(".")[0].lower()
                framework = FRAMEWORK_MAPPING.get(root)
                if framework:
                    frameworks.add(framework)
        except Exception:
            continue    
        
        
          
def _detect_js_imports(repository_path, frameworks):
    pattern = re.compile(r"(?:from|require\()['\"]([^'\"]+)")

    for file in _iter_files(repository_path, extensions={".js", ".jsx", ".ts", ".tsx"}):
        try:
            content = file.read_text(encoding="utf-8", errors="ignore")
            for module in pattern.findall(content):
                root = module.split("/")[0].lower()
                framework = FRAMEWORK_MAPPING.get(root)
                if framework:
                    frameworks.add(framework)
        except Exception:
            continue