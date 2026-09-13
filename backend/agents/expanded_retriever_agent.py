from services.retriever import retrieve_expanded_chunks
from state.state import CodePilotState

from langsmith import traceable


EXPANDED_TOP_K = 15
TOP_K_PER_QUERY = 5


def build_expanded_queries(question: str) -> list[str]:
    """
    Create multiple retrieval formulations for the same user question.

    The goal is to improve recall when the first semantic search
    finds a related symbol/file but misses the actual implementation.
    """

    queries = [
        question,

        f"implementation details for: {question}",

        f"source code function method algorithm for: {question}",

        f"how is this implemented in the code for: {question}",

        f"relevant files functions classes and implementation for: {question}",
    ]

    # Remove duplicate queries while preserving order.
    unique_queries = []

    for query in queries:
        query = query.strip()

        if query and query not in unique_queries:
            unique_queries.append(query)

    return unique_queries


@traceable(name="expanded_retriever_agent")
def expanded_retriever_agent(
    state: CodePilotState,
) -> CodePilotState:

    if state.get("error"):
        return state

    try:

        user_query = state.get("user_query")
        project_id = state.get("project_id")

        if not user_query or not project_id:
            raise ValueError(
                "Missing user_query or project_id."
            )

        # Build multiple retrieval queries.
        expanded_queries = build_expanded_queries(
            user_query
        )

        print("=" * 70)
        print("Expanded Retriever Agent")
        print("Original query:")
        print(user_query)
        print()
        print("Expanded queries:")

        for i, query in enumerate(
            expanded_queries,
            start=1,
        ):
            print(f"{i}. {query}")

        print("=" * 70)

        results = retrieve_expanded_chunks(
            queries=expanded_queries,
            project_id=project_id,
            top_k_per_query=TOP_K_PER_QUERY,
            final_top_k=EXPANDED_TOP_K,
        )
        
        print("\n" + "=" * 80)
        print("🔥 EXPANDED RETRIEVAL ACTUALLY RAN")
        print("Number of results:", len(results))

        for i, (chunk, score) in enumerate(results, start=1):
            print(f"\n--- RESULT {i} ---")
            print("File :", chunk.relative_path)
            print("Name :", chunk.name)
            print("Type :", chunk.chunk_type)
            print("Lines:", chunk.line_start, "-", chunk.line_end)
            print("Score:", round(float(score), 4))
            print("Text :", chunk.text[:1000])

        print("=" * 80 + "\n")

        retrieved_chunks = [
            {
                "relative_path": c.relative_path,
                "chunk_type": c.chunk_type,
                "name": c.name,
                "text": c.text,
                "line_start": c.line_start,
                "line_end": c.line_end,
                "score": float(score),
            }
            for c, score in results
        ]

        max_score = max(
            (
                chunk["score"]
                for chunk in retrieved_chunks
            ),
            default=0.0,
        )

        print("=" * 70)
        print("Expanded retrieval results")
        print("Chunks:", len(retrieved_chunks))
        print("Max score:", round(max_score, 4))

        for chunk in retrieved_chunks:
            print(
                f"{chunk['relative_path']} "
                f"| {chunk['name']} "
                f"| lines "
                f"{chunk['line_start']}-"
                f"{chunk['line_end']} "
                f"| score="
                f"{chunk['score']:.4f}"
            )

        print("=" * 70)

        return {
            **state,
            "retrieved_chunks": retrieved_chunks,
            "retrieval_done": True,
            "retrieval_attempts": (
                state.get("retrieval_attempts", 1) + 1
            ),
            "retrieval_max_score": max_score,
            "error": None,
        }

    except Exception as e:

        return {
            **state,
            "retrieval_done": False,
            "retrieval_attempts": 2,
            "retrieval_max_score": 0.0,
            "error": str(e),
        }