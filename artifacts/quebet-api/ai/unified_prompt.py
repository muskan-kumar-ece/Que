"""
Prompt builder for the Unified Smart Analysis endpoint.
Combines a circuit image, free-text problem description, and component list
into a single AI call that returns issues, risks, suggestions, and confidence.
The improvements array is derived from suggestions on the backend.
"""


def build_unified_prompt(problem: str, components: str) -> str:
    """
    Build a unified analysis prompt.  The image (if any) is sent separately
    as a vision input alongside this text prompt.

    Returns:
        Complete prompt string to send to the AI model.
    """
    return f"""You are a senior electronics engineer performing a comprehensive circuit analysis.

You have been given:
1. (Optionally) A circuit/PCB image — examine it carefully if present
2. Problem description: {problem}
3. Component list: {components}

Your task — combine all inputs to perform a thorough diagnosis:

STEP 1 — IMAGE SCAN (skip gracefully if no image)
Examine the image for component placement, trace routing, solder quality,
burnt marks, polarity indicators, and physical abnormalities.

STEP 2 — PROBLEM CORRELATION
Map the described problem against the image and component list.
Identify root causes and contributing factors.

STEP 3 — COMPONENT RISK ASSESSMENT
For each component in "{components}", assess its role and failure likelihood.

STEP 4 — SYNTHESIS
Produce specific, actionable findings.

Return ONLY valid JSON. No markdown, no explanation, no text outside the JSON object.
Use exactly this schema:

{{
  "issues": [
    "Specific issue — include component name or location where relevant"
  ],
  "risks": [
    "Risk factor that could cause or worsen the problem"
  ],
  "suggestions": [
    "Concrete, actionable fix or recommendation — be specific with component names and values"
  ],
  "confidence": "High | Medium | Low — one word then a brief reason"
}}

Requirements:
- issues: all identified problems; empty array if none found
- risks: potential failure modes or hazards; at least 1 even if circuit looks healthy
- suggestions: at least 3 actionable steps; name specific parts or values where possible
- confidence: reflect image clarity, problem specificity, and component list completeness
- Be specific — mention component names, pin numbers, trace locations where visible
- Do NOT fabricate details not supported by the image or description"""
