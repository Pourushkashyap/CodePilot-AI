# test/test_retriever_agent.py
from pathlib import Path

from services.retriever import retrieve_top_chunks
from config import DATABASE_PATH


def main():
    query = "Where does the interview process start?"

    print("Query:", query)
    print("\nSearching stored chunks...\n")

    results = retrieve_top_chunks(query, DATABASE_PATH, top_k=5)

    for rank, (chunk, score) in enumerate(results, start=1):
        print(f"#{rank}  score={score:.4f}")
        print(f"    {chunk.chunk_type}: {chunk.name}")
        print(f"    File: {chunk.relative_path} (lines {chunk.line_start}-{chunk.line_end})")
        print()


if __name__ == "__main__":
    main()