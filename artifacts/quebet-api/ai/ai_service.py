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
VISION_MODEL = "gpt-4o"          # vision-capable model for image analysis
TIMEOUT_SECONDS = 120             # generous timeout for complex analysis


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
# Internal helper — one raw AI call (text only)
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
# Internal helper — one raw AI call with vision (image + text)
# ---------------------------------------------------------------------------
def _ai_vision_call(image_data_url: str, prompt: str) -> str:
    """
    Sends an image (as a base64 data URL) together with a text prompt
    to the vision-capable model and returns raw string content.
    """
    response = client.chat.completions.create(
        model=VISION_MODEL,
        messages=[
            {
                "role": "user",
                "content": [
                    {
                        "type": "image_url",
                        "image_url": {
                            "url": image_data_url,
                            "detail": "high",
                        },
                    },
                    {
                        "type": "text",
                        "text": prompt,
                    },
                ],
            }
        ],
        max_completion_tokens=2000,
        timeout=TIMEOUT_SECONDS,
    )
    return response.choices[0].message.content or ""


# ---------------------------------------------------------------------------
# Public API — call_ai_strong()  (uses gpt-4o, text-only, for complex JSON)
# ---------------------------------------------------------------------------
def call_ai_strong(prompt: str) -> dict:
    """
    Sends a prompt to gpt-4o (text-only, no image) and returns a parsed Python dict.
    Use when gpt-5-mini refuses to produce complex nested JSON.

    Raises:
      ValueError  — invalid JSON after retries
      TimeoutError — request timed out
      RuntimeError — API failure
    """
    logger.info("→ Strong AI request (gpt-4o) | prompt length: %d chars", len(prompt))

    messages = [{"role": "user", "content": prompt}]

    try:
        response = client.chat.completions.create(
            model=VISION_MODEL,   # gpt-4o — handles nested JSON reliably
            messages=messages,
            max_completion_tokens=2000,
            timeout=TIMEOUT_SECONDS,
        )
        raw = response.choices[0].message.content or ""
    except Exception as exc:
        err_msg = str(exc).lower()
        if "timeout" in err_msg or "timed out" in err_msg:
            raise TimeoutError(f"Strong AI request timed out after {TIMEOUT_SECONDS}s") from exc
        raise RuntimeError(f"Strong AI API failure: {exc}") from exc

    logger.info("← Strong AI response | length: %d chars", len(raw))

    parsed = _try_parse_json(raw)
    if parsed is not None:
        logger.info("✓ Strong AI JSON parsed successfully")
        return parsed

    # Fix broken JSON
    fix_prompt = (
        "The text below was supposed to be valid JSON but failed to parse.\n"
        "Fix any syntax errors and return ONLY the corrected JSON object.\n"
        "Do NOT include explanation, markdown, or any text outside the JSON.\n\n"
        f"Broken text:\n{raw}"
    )
    try:
        fix_response = client.chat.completions.create(
            model=VISION_MODEL,
            messages=[{"role": "user", "content": fix_prompt}],
            max_completion_tokens=2000,
            timeout=TIMEOUT_SECONDS,
        )
        retry_raw = fix_response.choices[0].message.content or ""
    except Exception as exc:
        raise RuntimeError(f"Strong AI retry failed: {exc}") from exc

    parsed_retry = _try_parse_json(retry_raw)
    if parsed_retry is not None:
        logger.info("✓ Strong AI JSON recovered on retry")
        return parsed_retry

    raise ValueError(
        f"Strong AI returned invalid JSON after two attempts. "
        f"Last response (truncated): {retry_raw[:400]}"
    )


# ---------------------------------------------------------------------------
# Public API — call_ai_structured()  (system + user message pair)
# ---------------------------------------------------------------------------
def call_ai_structured(system_message: str, user_message: str) -> dict:
    """
    Sends a system + user message pair to the AI and returns a parsed Python dict.
    Use this when the model ignores a single user prompt — the system message
    primes the model to produce structured output reliably.

    Raises:
      ValueError  — invalid JSON after retries
      TimeoutError — request timed out
      RuntimeError — API failure
    """
    messages = [
        {"role": "system", "content": system_message},
        {"role": "user", "content": user_message},
    ]

    logger.info(
        "→ Structured AI request | system: %d chars | user: %d chars",
        len(system_message), len(user_message),
    )

    try:
        raw = _ai_call(messages)
    except Exception as exc:
        err_msg = str(exc).lower()
        if "timeout" in err_msg or "timed out" in err_msg:
            raise TimeoutError(f"AI request timed out after {TIMEOUT_SECONDS}s") from exc
        raise RuntimeError(f"AI API failure: {exc}") from exc

    logger.info("← Structured AI response | length: %d chars", len(raw))

    if not raw.strip():
        logger.warning("⚠ Empty response on structured call — retrying")
        try:
            raw = _ai_call(messages)
        except Exception as exc:
            raise RuntimeError(f"AI retry failed: {exc}") from exc
        logger.info("← Retry response | length: %d chars", len(raw))

    parsed = _try_parse_json(raw)
    if parsed is not None:
        logger.info("✓ Structured JSON parsed successfully")
        return parsed

    # Attempt JSON fix
    fix_prompt = (
        "The text below was supposed to be valid JSON but failed to parse.\n"
        "Fix any syntax errors and return ONLY the corrected JSON object.\n"
        "Do NOT include explanation, markdown, or any text outside the JSON.\n\n"
        f"Broken text:\n{raw}"
    )
    try:
        retry_raw = _ai_call([{"role": "user", "content": fix_prompt}])
    except Exception as exc:
        raise RuntimeError(f"AI JSON-fix call failed: {exc}") from exc

    parsed_retry = _try_parse_json(retry_raw)
    if parsed_retry is not None:
        logger.info("✓ JSON recovered on structured retry")
        return parsed_retry

    raise ValueError(
        f"Structured AI returned invalid JSON after two attempts. "
        f"Last response (truncated): {retry_raw[:400]}"
    )


# ---------------------------------------------------------------------------
# Public API — call_ai()   (text-only, existing endpoints)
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


# ---------------------------------------------------------------------------
# Public API — call_ai_with_image()   (vision endpoint)
# ---------------------------------------------------------------------------
def call_ai_with_image(image_data_url: str, prompt: str) -> dict:
    """
    Sends an image data URL + prompt to the vision model and returns a parsed dict.

    Args:
        image_data_url: Full data URL, e.g. "data:image/jpeg;base64,/9j/4AAQ..."
        prompt:         Text instructions for the vision model.

    Flow:
      1. Send image + prompt, try to parse JSON response.
      2. If parse fails, retry with a JSON-fix prompt (text-only model).
      3. If still fails, raise ValueError.

    Raises:
      ValueError  — invalid JSON after retries
      TimeoutError — request timed out
      RuntimeError — API failure
    """
    logger.info(
        "→ Incoming vision AI request | image size: %d chars | prompt: %d chars",
        len(image_data_url), len(prompt),
    )

    # --- Attempt 1: vision call ---
    try:
        raw = _ai_vision_call(image_data_url, prompt)
    except Exception as exc:
        err_msg = str(exc).lower()
        if "timeout" in err_msg or "timed out" in err_msg:
            logger.error("Vision AI request timed out after %ds", TIMEOUT_SECONDS)
            raise TimeoutError(f"Vision AI request timed out after {TIMEOUT_SECONDS}s") from exc
        logger.error("Vision AI API call failed: %s", exc)
        raise RuntimeError(f"Vision AI API failure: {exc}") from exc

    logger.info("← Vision AI response received | length: %d chars", len(raw))

    parsed = _try_parse_json(raw)
    if parsed is not None:
        logger.info("✓ Vision JSON parsed on first attempt")
        return parsed

    # --- Attempt 2: fix broken JSON (text-only model) ---
    logger.warning("⚠ Vision parse failed — retrying with JSON-fix prompt")
    fix_prompt = (
        "The text below was supposed to be valid JSON but failed to parse.\n"
        "Fix any syntax errors and return ONLY the corrected JSON object.\n"
        "Do NOT include explanation, markdown, or any text outside the JSON.\n\n"
        f"Broken text:\n{raw}"
    )

    try:
        retry_raw = _ai_call([{"role": "user", "content": fix_prompt}])
    except Exception as exc:
        logger.error("Vision retry call failed: %s", exc)
        raise RuntimeError(f"Vision AI retry call failed: {exc}") from exc

    parsed_retry = _try_parse_json(retry_raw)
    if parsed_retry is not None:
        logger.info("✓ Vision JSON recovered on retry")
        return parsed_retry

    logger.error("✗ Vision JSON could not be recovered after retry")
    raise ValueError(
        f"Vision AI returned invalid JSON after two attempts. "
        f"Last response (truncated): {retry_raw[:400]}"
    )
