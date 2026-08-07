import os
import time

from dotenv import load_dotenv
from langchain_groq import ChatGroq

from services.cost_calculator import estimate_cost
from services.model_registry import TASK_MODELS

load_dotenv()


class LLMGateway:
    """
    Central gateway for all LLM requests.

    Responsibilities:
    - Model Routing
    - Client Reuse
    - Retry Logic
    - Latency Logging
    - Token Usage Tracking
    - Cost Estimation
    """

    def __init__(self):
        self._clients = {}

    def _get_client(
        self,
        model: str,
        temperature: float,
    ):
        key = (model, temperature)

        if key not in self._clients:
            self._clients[key] = ChatGroq(
                model=model,
                temperature=temperature,
                api_key=os.environ["GROQ_API_KEY"],
            )

        return self._clients[key]

    def invoke(
        self,
        *,
        task: str,
        messages,
        temperature: float = 0,
        max_retries: int = 3,
        **kwargs,
    ):

        if task not in TASK_MODELS:
            raise ValueError(f"Unknown LLM task: {task}")

        model = TASK_MODELS[task]

        llm = self._get_client(model, temperature)

        last_error = None

        for attempt in range(max_retries):

            try:

                start = time.perf_counter()

                response = llm.invoke(
                    messages,
                    **kwargs,
                )

                latency = (time.perf_counter() - start) * 1000

                # -----------------------------
                # Token Usage
                # -----------------------------

                usage = getattr(response, "usage_metadata", {}) or {}

                prompt_tokens = (
                    usage.get("input_tokens")
                    or usage.get("prompt_tokens")
                    or 0
                )

                completion_tokens = (
                    usage.get("output_tokens")
                    or usage.get("completion_tokens")
                    or 0
                )

                total_tokens = (
                    usage.get("total_tokens")
                    or prompt_tokens + completion_tokens
                )

                # -----------------------------
                # Cost Estimation
                # -----------------------------

                estimated_cost = estimate_cost(
                    model=model,
                    prompt_tokens=prompt_tokens,
                    completion_tokens=completion_tokens,
                )

                # -----------------------------
                # Logging
                # -----------------------------

                print("=" * 70)
                print("LLM Gateway")
                print(f"Task              : {task}")
                print(f"Model             : {model}")
                print(f"Latency           : {latency:.2f} ms")
                print(f"Temperature       : {temperature}")
                print()

                print(f"Prompt Tokens     : {prompt_tokens}")
                print(f"Completion Tokens : {completion_tokens}")
                print(f"Total Tokens      : {total_tokens}")
                print()

                print(f"Estimated Cost    : ${estimated_cost:.8f}")
                print("=" * 70)

                return response

            except Exception as exc:

                last_error = exc

                if attempt < max_retries - 1:

                    wait = min(2 ** attempt, 8)

                    print("=" * 70)
                    print("LLM Gateway Retry")
                    print(f"Task    : {task}")
                    print(f"Attempt : {attempt + 1}/{max_retries}")
                    print(f"Waiting : {wait}s")
                    print(f"Reason  : {exc}")
                    print("=" * 70)

                    time.sleep(wait)

        raise RuntimeError(
            f"LLM request failed after {max_retries} attempts.\n"
            f"{last_error}"
        )


gateway = LLMGateway()