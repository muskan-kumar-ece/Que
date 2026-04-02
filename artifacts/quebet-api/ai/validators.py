"""
Response validators — check that AI output has the required fields
before returning data to the client.
"""

from typing import Any


def validate_diagnose(data: Any) -> tuple[bool, str | None]:
    """
    Expected shape:
      { "issues": [...], "checks": [...], "confidence": "..." }
    """
    if not isinstance(data, dict):
        return False, "AI response is not a JSON object"
    if not isinstance(data.get("issues"), list):
        return False, "Missing or invalid 'issues' list in AI response"
    if not isinstance(data.get("checks"), list):
        return False, "Missing or invalid 'checks' list in AI response"
    if not isinstance(data.get("confidence"), str):
        return False, "Missing or invalid 'confidence' string in AI response"
    return True, None


def validate_analyze(data: Any) -> tuple[bool, str | None]:
    """
    Expected shape:
      { "score": 0-100, "risks": [...], "fixes": [...] }
    """
    if not isinstance(data, dict):
        return False, "AI response is not a JSON object"
    if not isinstance(data.get("score"), (int, float)):
        return False, "Missing or invalid 'score' number in AI response"
    if not isinstance(data.get("risks"), list):
        return False, "Missing or invalid 'risks' list in AI response"
    if not isinstance(data.get("fixes"), list):
        return False, "Missing or invalid 'fixes' list in AI response"
    return True, None


def validate_debug_guide(data: Any) -> tuple[bool, str | None]:
    """
    Expected shape:
      { "steps": [...], ... }
    """
    if not isinstance(data, dict):
        return False, "AI response is not a JSON object"
    if not isinstance(data.get("steps"), list):
        return False, "Missing or invalid 'steps' list in AI response"
    return True, None
