# agents/embedding_agent.py

from pathlib import Path

from services.chunk_builder import build_chunks
from services.embedding_gateway import embedding_gateway
from services.chunk_store import save_chunks
from state.state import CodePilotState


def embedding_agent(
    state: CodePilotState,
) -> CodePilotState:

    if state.get("error"):
        return state

    try:

        parsed_files = state.get("parsed_files")
        project_id = state.get("project_id")
        repository_path = state.get("repository_path")

        if not parsed_files:
            raise ValueError(
                "Missing parsed_files."
            )

        if not project_id:
            raise ValueError(
                "Missing project_id."
            )

        if not repository_path:
            raise ValueError(
                "Missing repository_path. "
                "Cannot read source code for chunks."
            )

        chunks = build_chunks(
            parsed_files=parsed_files,
            project_id=project_id,
            repository_path=Path(repository_path),
        )
        
        print("=" * 80)
        print("CHECKING GENERATED CHUNKS")
        print("=" * 80)

        for chunk in chunks:

            if (
                chunk.name == "extractMFCC"
                or "MFCC" in chunk.text
            ):
                print("\nFOUND MFCC CHUNK")
                print("File:", chunk.relative_path)
                print("Name:", chunk.name)
                print("Lines:", chunk.line_start, "-", chunk.line_end)
                print("TEXT:")
                print(chunk.text)

        print("=" * 80)

        texts = [
            chunk.text
            for chunk in chunks
        ]

        embeddings = embedding_gateway.embed(
            texts
        )

        for chunk, embedding in zip(
            chunks,
            embeddings,
        ):
            chunk.embedding = embedding

        save_chunks(chunks)

        return {
            **state,
            "chunks": chunks,
            "total_chunks": len(chunks),
            "repository_embedded": True,
            "error": None,
        }

    except Exception as e:

        return {
            **state,
            "repository_embedded": False,
            "error": str(e),
        }