import os
import json
import logging
from openai import OpenAI

# ---------------------------------------------------------------------------
# Logging setup — prints to stdout, visible in the workflow console
# ---------------------------------------------------------------------------
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger("quebet.ai")

# ---------------------------------------------------------------------------
# OpenAI client — credentials auto-set by Replit AI Integrations
# ---------------------------------------------------------------------------
client = OpenAI(
    base_url=os.environ.get("AI_INTEGRATIONS_OPENAI_BASE_URL"),
    api_key=os.environ.get("AI_INTEGRATIONS_OPENAI_API_KEY", "replit"),
)

MODEL = "gpt-5-mini"
TIMEOUT_SECONDS = 120  # generous timeout for complex circuit analysis


# ---------------------------------------------------------------------------
# Internal helper — strips markdown fences and parses JSON
# ---------------------------------------------------------------------------
def _try_parse_json(raw: str) -> dict | None:
    """
    Attempts to parse raw text as JSON.
    Strips ```json ... ``` fences if present.
    Returns the parsed dict, or None if parsing fails.
    """
    text = raw.strip()

    # Strip markdown code fences
    if text.startswith("```"):
        parts = text.split("```")
        # parts[1] contains the inner content (may start with "json\n")
        inner = parts[1] if len(parts) > 1 else text
        if inner.lower().startswith("json"):
            inner = inner[4:]
        text = inner.strip()

    try:
        return json.loads(text)
    except (json.JSONDecodeError, ValueError):
        return None


# ---------------------------------------------------------------------------
# Internal helper — one raw AI call
# ---------------------------------------------------------------------------
def _ai_call(messages: list[dict]) -> str:
    """Sends messages to the AI and returns raw string content."""
    response = client.chat.completions.create(
        model=MODEL,
        messages=messages,
        max_completion_tokens=2000,
        timeout=TIMEOUT_SECONDS,
    )
    return response.choices[0].message.content or ""


# ---------------------------------------------------------------------------
# Public API — call_ai()
# ---------------------------------------------------------------------------
def call_ai(prompt: str) -> dict:
    """
    Sends a prompt to the AI and returns a parsed Python dict.

    Flow:
      1. Send the prompt and try to parse the response as JSON.
      2. If parsing fails, send a second "fix this JSON" request.
      3. If still fails, raise ValueError with a structured error message.

    Raises:
      ValueError  — when JSON cannot be recovered after retry
      TimeoutError — when the AI request times out
      RuntimeError — for other API failures
    """
    logger.info("→ Incoming AI request | prompt length: %d chars", len(prompt))
    logger.debug("Prompt preview: %s...", prompt[:200])

    # --- Attempt 1: initial call ---
    try:
        raw = _ai_call([{"role": "user", "content": prompt}])
    except Exception as exc:
        err_msg = str(exc).lower()
        if "timeout" in err_msg or "timed out" in err_msg:
            logger.error("AI request timed out after %ds", TIMEOUT_SECONDS)
            raise TimeoutError(f"AI request timed out after {TIMEOUT_SECONDS}s") from exc
        logger.error("AI API call failed: %s", exc)
        raise RuntimeError(f"AI API failure: {exc}") from exc

    logger.info("← AI response received | length: %d chars", len(raw))
    logger.debug("Raw response preview: %s...", raw[:300])

    parsed = _try_parse_json(raw)
    if parsed is not None:
        logger.info("✓ JSON parsed successfully on first attempt")
        return parsed

    # --- Attempt 2: ask the AI to fix its own broken JSON ---
    logger.warning("⚠ First parse failed — retrying with JSON-fix prompt")

    fix_prompt = (
        "The text below was supposed to be valid JSON but failed to parse.\n"
        "Fix any syntax errors and return ONLY the corrected JSON object.\n"
        "Do NOT include explanation, markdown, or any text outside the JSON.\n\n"
        f"Broken text:\n{raw}"
    )

    try:
        retry_raw = _ai_call([{"role": "user", "content": fix_prompt}])
    except Exception as exc:
        logger.error("Retry AI call failed: %s", exc)
        raise RuntimeError(f"AI retry call failed: {exc}") from exc

    logger.info("← Retry response received | length: %d chars", len(retry_raw))

    parsed_retry = _try_parse_json(retry_raw)
    if parsed_retry is not None:
        logger.info("✓ JSON recovered on retry")
        return parsed_retry

    # --- Both attempts failed ---
    logger.error("✗ JSON could not be recovered after retry")
    raise ValueError(
        f"AI returned invalid JSON after two attempts. "
        f"Last response (truncated): {retry_raw[:400]}"
    )
