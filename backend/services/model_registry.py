"""
Maps every AI task to the model that should execute it.

Changing models later only requires editing this file.
"""

TASK_MODELS = {

    # Fast models
    "intent": "openai/gpt-oss-20b",

    "input_guard": "openai/gpt-oss-20b",

    "retrieval_guard": "openai/gpt-oss-20b",

    "answer_validation": "openai/gpt-oss-20b",

    "casual": "openai/gpt-oss-20b",

    # Heavy reasoning
    "answer_generation": "openai/gpt-oss-120b",

    "project_overview": "openai/gpt-oss-120b",
}