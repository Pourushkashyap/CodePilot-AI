from services.chunk_store import search_similar_chunks
from services.embedding_client import embed_texts


def retrieve_top_chunks(
    query: str,
    project_id: str,
    top_k: int = 5,
):
    """
    Retrieve the most semantically similar code chunks.
    """

    query_embedding = embed_texts([query])[0]

    return search_similar_chunks(
        project_id,
        query_embedding,
        top_k,
    )


def retrieve_expanded_chunks(
    queries: list[str],
    project_id: str,
    top_k_per_query: int = 5,
    final_top_k: int = 15,
):
    """
    Perform multiple semantic searches using different formulations
    of the same question.

    Results are deduplicated by file + line range and ranked by
    their best similarity score.
    """

    all_results = {}

    # Generate embeddings for all queries in one call.
    embeddings = embed_texts(queries)

    for query, embedding in zip(queries, embeddings):

        results = search_similar_chunks(
            project_id,
            embedding,
            top_k_per_query,
        )

        for chunk, score in results:

            key = (
                chunk.relative_path,
                chunk.line_start,
                chunk.line_end,
            )

            score = float(score)

            if key not in all_results:
                all_results[key] = {
                    "chunk": chunk,
                    "score": score,
                }
            else:
                # Keep the strongest similarity score.
                all_results[key]["score"] = max(
                    all_results[key]["score"],
                    score,
                )

    # Sort by strongest similarity.
    ranked = sorted(
        all_results.values(),
        key=lambda item: item["score"],
        reverse=True,
    )

    return [
        (item["chunk"], item["score"])
        for item in ranked[:final_top_k]
    ]