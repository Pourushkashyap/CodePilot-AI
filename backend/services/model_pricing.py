"""
Model pricing (USD per 1M tokens).

Update this file whenever provider pricing changes.
"""

MODEL_PRICING = {

    "llama-3.1-8b-instant": {
        "provider": "Groq",
        "input_cost_per_million": 0.05,
        "output_cost_per_million": 0.08,
    },

    "llama-3.3-70b-versatile": {
        "provider": "Groq",
        "input_cost_per_million": 0.59,
        "output_cost_per_million": 0.79,
    },

}