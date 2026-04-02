"""
Component Helper service.

Logic:
  1. Normalise the component name to uppercase.
  2. Check the local COMPONENTS_DB first — returns instantly, no AI needed.
  3. If not found, call the AI with a structured prompt and parse the result.
  4. Always returns { "source": "database" | "ai", "data": {...} }
"""

import logging

from .ai_service import call_ai
from .component_prompt import build_component_prompt
from .components_db import COMPONENTS_DB

logger = logging.getLogger("quebet.component")


def get_component_info(component_name: str) -> dict:
    """
    Look up a component by name.

    Returns a dict with:
      - source: "database" if found locally, "ai" if looked up via AI
      - data:   the component info dict

    Raises:
      TimeoutError, RuntimeError, ValueError  (propagated from call_ai)
    """
    key = component_name.strip().upper()

    # --- Local DB hit ---
    if key in COMPONENTS_DB:
        logger.info("Component '%s' → local database hit", key)
        return {
            "source": "database",
            "data": COMPONENTS_DB[key],
        }

    # --- AI fallback ---
    logger.info("Component '%s' not in local DB → calling AI", key)
    prompt = build_component_prompt(component_name.strip())

    # call_ai raises TimeoutError / RuntimeError / ValueError on failure
    ai_result = call_ai(prompt)

    # Ensure the AI result has the expected top-level keys
    if not isinstance(ai_result, dict):
        raise ValueError("AI returned non-dict response for component lookup")

    # Normalise: make sure 'name' is set
    if "name" not in ai_result:
        ai_result["name"] = component_name.strip()

    return {
        "source": "ai",
        "data": ai_result,
    }
