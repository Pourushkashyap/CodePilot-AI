# test/test_embedding_agent.py
from pathlib import Path

from services.repository_service import ingest_repository
from services.code_parser import parse_files
from services.chunk_builder import build_chunks
from services.embedding_client import embed_texts
from services.chunk_store import init_db, save_chunks
from config import DATABASE_PATH


def main():
    repository_path = Path(r"D:\Interview agent")

    project, scan = ingest_repository(repository_path)
    parse_result = parse_files(scan.files)
    chunks = build_chunks(parse_result.parsed_files)

    print("Total chunks built:", len(chunks))

    print("\nSample chunk texts (first 3):")
    for chunk in chunks[:3]:
        print(f"\n--- {chunk.chunk_type}: {chunk.name} ---")
        print(chunk.text)

    print("\nGenerating embeddings...")
    texts = [c.text for c in chunks]
    embeddings = embed_texts(texts)

    for chunk, embedding in zip(chunks, embeddings):
        chunk.embedding = embedding

    print(f"Embedding dimensions: {len(embeddings[0])}")

    init_db(DATABASE_PATH)
    save_chunks(DATABASE_PATH, chunks)

    print(f"\nSaved {len(chunks)} chunks to {DATABASE_PATH}")


if __name__ == "__main__":
    main()