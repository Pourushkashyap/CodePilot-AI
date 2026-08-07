"""
Maps every AI task to the model that should execute it.

Changing models later only requires editing this file.
"""

TASK_MODELS = {

    # Fast models
    "intent": "llama-3.1-8b-instant",

    "input_guard": "llama-3.1-8b-instant",

    "retrieval_guard": "llama-3.1-8b-instant",

    "answer_validation": "llama-3.1-8b-instant",

    "casual": "llama-3.1-8b-instant",

    # Heavy reasoning
    "answer_generation": "llama-3.3-70b-versatile",

    "project_overview": "llama-3.3-70b-versatile",
}