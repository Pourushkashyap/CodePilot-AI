from services.model_pricing import MODEL_PRICING


def estimate_cost(
    model: str,
    prompt_tokens: int,
    completion_tokens: int,
) -> float:
    """
    Estimate the cost of a single LLM request.
    """

    pricing = MODEL_PRICING.get(model)

    if pricing is None:
        return 0.0

    input_cost = (
        prompt_tokens
        * pricing["input_cost_per_million"]
        / 1_000_000
    )

    output_cost = (
        completion_tokens
        * pricing["output_cost_per_million"]
        / 1_000_000
    )

    return round(input_cost + output_cost, 8)