import re
import logging

logger = logging.getLogger("quebet.sanitize")

MAX_INPUT_LENGTH = 2000

_INJECTION_PATTERNS = [
    re.compile(r"ignore\s+(all\s+)?previous\s+instructions", re.IGNORECASE),
    re.compile(r"ignore\s+(all\s+)?above\s+instructions", re.IGNORECASE),
    re.compile(r"disregard\s+(all\s+)?previous", re.IGNORECASE),
    re.compile(r"system\s*prompt", re.IGNORECASE),
    re.compile(r"you\s+are\s+(now\s+)?(chatgpt|gpt|an?\s+ai)", re.IGNORECASE),
    re.compile(r"act\s+as\s+(if\s+)?(you\s+are|a\s+)", re.IGNORECASE),
    re.compile(r"new\s+instructions?\s*:", re.IGNORECASE),
    re.compile(r"override\s+(the\s+)?(system|instructions)", re.IGNORECASE),
    re.compile(r"forget\s+(everything|all|your)", re.IGNORECASE),
    re.compile(r"do\s+not\s+follow\s+(the|your)", re.IGNORECASE),
    re.compile(r"jailbreak", re.IGNORECASE),
    re.compile(r"DAN\s+mode", re.IGNORECASE),
    re.compile(r"pretend\s+(you|that)\s+(are|is)", re.IGNORECASE),
    re.compile(r"\[\s*SYSTEM\s*\]", re.IGNORECASE),
    re.compile(r"<\s*\|?\s*im_start\s*\|?\s*>", re.IGNORECASE),
    re.compile(r"```\s*system", re.IGNORECASE),
]

_HTML_TAG_RE = re.compile(r"<\s*/?\s*(?:script|style|iframe|object|embed|form|input|button|link|meta|base|svg|math|applet)[^>]*>", re.IGNORECASE)
_SCRIPT_RE = re.compile(r"<\s*script[^>]*>.*?<\s*/\s*script\s*>", re.IGNORECASE | re.DOTALL)
_MULTI_SPACE_RE = re.compile(r"[ \t]{3,}")


def sanitize_input(text: str) -> str:
    if not text:
        return ""

    cleaned = _SCRIPT_RE.sub("", text)
    cleaned = _HTML_TAG_RE.sub("", cleaned)
    cleaned = _MULTI_SPACE_RE.sub("  ", cleaned)

    for pattern in _INJECTION_PATTERNS:
        match = pattern.search(cleaned)
        if match:
            logger.warning(
                "Prompt injection attempt blocked: '%s' in input: '%.80s…'",
                match.group(), text,
            )
            cleaned = pattern.sub("[REMOVED]", cleaned)

    cleaned = cleaned.strip()

    if len(cleaned) > MAX_INPUT_LENGTH:
        logger.warning(
            "Input truncated from %d to %d chars", len(cleaned), MAX_INPUT_LENGTH,
        )
        cleaned = cleaned[:MAX_INPUT_LENGTH]

    return cleaned
