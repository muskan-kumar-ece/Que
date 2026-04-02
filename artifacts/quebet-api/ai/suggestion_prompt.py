"""
Prompt builder for the Smart Suggestion Engine.

Exports:
    SYSTEM_MESSAGE   — static system role that primes the model for JSON output
    build_user_message() — builds the dynamic user message with circuit context
"""

SYSTEM_MESSAGE = (
    "You are a senior electronics design engineer specialising in circuit optimisation, "
    "component selection, and fault diagnosis. "
    "You always respond with ONLY a valid JSON object — no prose, no markdown, no explanation. "
    "Your JSON must match this exact schema:\n"
    "{\n"
    '  "improvements": [\n'
    "    {\n"
    '      "problem": "The specific issue or risk this addresses",\n'
    '      "suggestion": "Concrete action to take, one sentence",\n'
    '      "replacement": "Specific part number, value, or technique",\n'
    '      "reason": "Why this is better — 1 to 2 sentences with technical justification"\n'
    "    }\n"
    "  ]\n"
    "}\n"
    "Produce 2–5 improvements. Be specific — vague answers like 'use better components' "
    "are not acceptable. If a part replacement is not applicable, name a concrete technique."
)


def build_user_message(
    problem: str,
    components: str,
    issues: list[str],
    risks: list[str],
) -> str:
    """
    Build the user-turn message with circuit context.

    Args:
        problem:    Free-text problem description from the user.
        components: Comma-separated component list.
        issues:     List of identified issues.
        risks:      List of identified risks.

    Returns:
        Formatted user message string.
    """
    issues_block = "\n".join(f"  - {i}" for i in issues) if issues else "  (none provided)"
    risks_block = "\n".join(f"  - {r}" for r in risks) if risks else "  (none provided)"

    return (
        f"Review this circuit and produce improvement recommendations.\n\n"
        f"PROBLEM:\n  {problem}\n\n"
        f"COMPONENTS IN USE:\n  {components}\n\n"
        f"IDENTIFIED ISSUES:\n{issues_block}\n\n"
        f"IDENTIFIED RISKS:\n{risks_block}\n\n"
        "Return ONLY the JSON object. No preamble, no explanation."
    )
