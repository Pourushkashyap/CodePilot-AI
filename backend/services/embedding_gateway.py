import time

from services.embedding_client import embed_texts


class EmbeddingGateway:
    """
    Central gateway for all embedding requests.
    """

    def embed(
        self,
        texts: list[str],
    ) -> list[list[float]]:

        if not texts:
            return []

        start = time.perf_counter()

        embeddings = embed_texts(texts)

        latency_ms = (time.perf_counter() - start) * 1000

        print("=" * 60)
        print("Embedding Gateway")
        print(f"Chunks   : {len(texts)}")
        print(f"Vectors  : {len(embeddings)}")
        print(f"Latency  : {latency_ms:.2f} ms")
        print("=" * 60)

        return embeddings


embedding_gateway = EmbeddingGateway()