# test/test_answer_agent.py
from pathlib import Path

from services.repository_service import ingest_repository
from services.retriever import retrieve_top_chunks
from services.context_builder import build_structured_context
from services.answer_generator import generate_answer
from config import DATABASE_PATH

REPOSITORY_PATH = Path(r"D:\Interview agent")


def main():
    project, scan = ingest_repository(REPOSITORY_PATH)

    query = "on which basis different question generated in backend agent portion"

    print("Question:", query)

    results = retrieve_top_chunks(query, DATABASE_PATH, top_k=5)

    retrieved_chunks = [
        {
            "relative_path": chunk.relative_path,
            "chunk_type": chunk.chunk_type,
            "name": chunk.name,
            "text": chunk.text,
            "line_start": chunk.line_start,
            "line_end": chunk.line_end,
        }
        for chunk, score in results
    ]

    context = build_structured_context(
        project_name=project.project_name,
        project_type=project.project_type,
        languages=sorted(scan.languages),
        frameworks=sorted(scan.frameworks),
        total_files=scan.total_files,
        total_folders=scan.total_folders,
        retrieved_chunks=retrieved_chunks,
        repository_path=REPOSITORY_PATH,
    )

    print("\n========== STRUCTURED CONTEXT ==========")
    print(context)

    print("\n========== GENERATING ANSWER ==========")
    answer = generate_answer(query, context)

    print("\n========== ANSWER ==========")
    print(answer)


if __name__ == "__main__":
    main()