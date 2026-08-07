import os
import time

from dotenv import load_dotenv
from google import genai

load_dotenv()

_client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])

_MODEL = "gemini-embedding-001"

_BATCH_SIZE = 50


def embed_texts(texts: list[str]) -> list[list[float]]:
    """
    Generate embeddings for a list of texts.
    """

    all_embeddings = []

    for i in range(0, len(texts), _BATCH_SIZE):

        batch = texts[i : i + _BATCH_SIZE]

        embeddings = _embed_batch_with_retry(batch)

        all_embeddings.extend(embeddings)

    return all_embeddings


def _embed_batch_with_retry(
    batch: list[str],
    max_retries: int = 3,
) -> list[list[float]]:
    """
    Embed a batch with exponential backoff.
    """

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

            if attempt < max_retries - 1:

                wait = 2**attempt

                print(
                    f"Embedding retry {attempt + 1}/{max_retries} "
                    f"(waiting {wait}s)"
                )

                time.sleep(wait)

    raise RuntimeError(
        f"Embedding failed after {max_retries} retries.\n{last_error}"
    )