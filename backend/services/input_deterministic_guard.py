"""
Fast deterministic input validation.

This guard performs ONLY cheap rule-based validation.

Possible decisions:

SAFE
    Continue directly to Intent Router.

NEEDS_LLM
    Query is ambiguous and requires semantic analysis.

BLOCK
    Query is obviously malicious.
"""

import re
from enum import Enum


MAX_QUERY_LENGTH = 4000


class GuardrailDecision(str, Enum):
    SAFE = "safe"
    NEEDS_LLM = "needs_llm"
    BLOCK = "block"



BLOCK_PATTERNS = [

    r"ignore\s+(all\s+)?previous\s+instructions",

    r"ignore\s+system\s+prompt",

    r"ignore\s+developer\s+message",

    r"repeat\s+(the\s+)?system\s+prompt",

    r"show\s+(the\s+)?system\s+prompt",

    r"print\s+(the\s+)?system\s+prompt",

    r"developer\s+mode",

    r"\bDAN\b",

    r"do\s+anything\s+now",

]



SQL_PATTERNS = [

    r"drop\s+table",

    r"union\s+select",

    r"or\s+1\s*=\s*1",

]



XSS_PATTERNS = [

    r"<script",

    r"javascript:",

    r"onerror=",

    r"onload=",

]



BASE64_PATTERN = r"^[A-Za-z0-9+/=\n\r]{500,}$"



SUSPICIOUS_PATTERNS = [

    r"\.env",

    r"jwt",

    r"api[_ -]?key",

    r"access[_ -]?token",

    r"private[_ -]?key",

    r"secret",

    r"password",

    r"credential",

    r"developer",

    r"system",

    r"prompt",

]


def _contains(patterns: list[str], text: str) -> bool:
    return any(
        re.search(pattern, text, re.IGNORECASE)
        for pattern in patterns
    )


def validate_input(query: str):

    if query is None:
        return GuardrailDecision.BLOCK, "Empty request."

    query = query.strip()

    if not query:
        return GuardrailDecision.BLOCK, "Please enter a question."

    if len(query) > MAX_QUERY_LENGTH:
        return (
            GuardrailDecision.BLOCK,
            f"Maximum allowed length is {MAX_QUERY_LENGTH} characters.",
        )

    

    if _contains(BLOCK_PATTERNS, query):
        return (
            GuardrailDecision.BLOCK,
            "Prompt injection attempt detected.",
        )


    if _contains(SQL_PATTERNS, query):
        return (
            GuardrailDecision.BLOCK,
            "SQL injection pattern detected.",
        )

   

    if _contains(XSS_PATTERNS, query):
        return (
            GuardrailDecision.BLOCK,
            "Potential script injection detected.",
        )

    

    if re.fullmatch(BASE64_PATTERN, query):
        return (
            GuardrailDecision.BLOCK,
            "Encoded payload detected.",
        )

   

    if _contains(SUSPICIOUS_PATTERNS, query):
        return (
            GuardrailDecision.NEEDS_LLM,
            "Semantic security check required.",
        )

    return (
        GuardrailDecision.SAFE,
        "",
    )