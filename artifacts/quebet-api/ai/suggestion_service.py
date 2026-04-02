"""
Smart Suggestion Engine — standalone /suggest endpoint.
Uses a single user-prompt call (same pattern as unified analysis) to produce
component replacements and design improvements.
"""

import logging

from .ai_service import call_ai_strong

logger = logging.getLogger("quebet.suggestion")


def _build_suggest_prompt(
    problem: str,
    components: str,
    issues: list[str],
    risks: list[str],
) -> str:
    issues_block = "\n".join(f"  - {i}" for i in issues) if issues else "  (none listed)"
    risks_block = "\n".join(f"  - {r}" for r in risks) if risks else "  (none listed)"

    return f"""You are a senior electronics design engineer specialising in circuit optimisation.

Circuit context:
  Problem: {problem}
  Components: {components}

Identified issues:
{issues_block}

Identified risks:
{risks_block}

Produce 2-4 specific, actionable improvement recommendations.
For each improvement, address a concrete issue or risk from the list above.
Name exact part numbers, values, or techniques (e.g. AMS1117-3.3, XL4016, 0.1µF MLCC).

Return ONLY valid JSON, no markdown, no explanation:

{{
  "improvements": [
    {{
      "problem": "The specific issue or risk this addresses",
      "suggestion": "Concrete action to take, one sentence",
      "replacement": "Specific part number, value, or technique",
      "reason": "Why this is better — 1-2 technical sentences"
    }}
  ]
}}"""


def get_suggestions(
    problem: str,
    components: str,
    issues: list[str],
    risks: list[str],
) -> list[dict]:
    """
    Generate improvement suggestions for a circuit.

    Returns list of improvement dicts with keys:
        problem, suggestion, replacement, reason
    """
    logger.info(
        "Building suggestions | issues: %d | risks: %d | components: %s",
        len(issues), len(risks), components[:60],
    )

    prompt = _build_suggest_prompt(problem, components, issues, risks)
    result = call_ai_strong(prompt)

    improvements = result.get("improvements", [])

    if not isinstance(improvements, list):
        logger.warning("AI returned non-list improvements — defaulting to empty")
        improvements = []

    normalised = []
    for item in improvements:
        if not isinstance(item, dict):
            continue
        normalised.append({
            "problem": str(item.get("problem", "")),
            "suggestion": str(item.get("suggestion", "")),
            "replacement": str(item.get("replacement", "")),
            "reason": str(item.get("reason", "")),
        })

    logger.info("Suggestion engine complete | %d improvements generated", len(normalised))
    return normalised
