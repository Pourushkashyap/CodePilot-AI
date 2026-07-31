# services/embedding_client.py
import os
import time
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

_client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
_MODEL = "gemini-embedding-001"
_BATCH_SIZE = 50  # SDK supports up to ~100 per call


def embed_texts(texts: list[str]) -> list[list[float]]:
    all_embeddings: list[list[float]] = []

    for i in range(0, len(texts), _BATCH_SIZE):
        batch = texts[i:i + _BATCH_SIZE]
        embeddings = _embed_batch_with_retry(batch)
        all_embeddings.extend(embeddings)

    return all_embeddings


def _embed_batch_with_retry(batch: list[str], max_retries: int = 3) -> list[list[float]]:
    last_error = None

    for attempt in range(max_retries):
        try:
            result = _client.models.embed_content(
                model=_MODEL,
                contents=batch,
            )
            return [e.values for e in result.embeddings]

        except Exception as e:
            last_error = e
            time.sleep(2 ** attempt)

    raise RuntimeError(f"Embedding failed after {max_retries} retries: {last_error}")