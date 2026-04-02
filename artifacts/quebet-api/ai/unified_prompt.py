"""
Prompt builder for the Unified Smart Analysis endpoint.
Combines a circuit image, free-text problem description, and component list
into a single AI call that returns issues, risks, suggestions, and a confidence rating.
"""


def build_unified_prompt(problem: str, components: str) -> str:
    """
    Build a unified analysis prompt using the provided problem description and component list.
    The image is sent separately as a vision input alongside this prompt.

    Args:
        problem:    Free-text description of the observed problem or symptom.
        components: Comma-separated list of components in the circuit.

    Returns:
        Complete prompt string to send to the vision model.
    """
    return f"""You are a senior electronics engineer performing a comprehensive circuit analysis.

You have been given:
1. A circuit/PCB image (examine it carefully)
2. Problem description: {problem}
3. Component list: {components}

Your task — combine all three inputs to perform a thorough diagnosis:

STEP 1 — IMAGE SCAN
Examine the image for visible component placements, trace routing, solder quality, burnt marks,
polarity indicators, and any physical abnormalities.

STEP 2 — PROBLEM CORRELATION
Map the described problem ("{problem}") against what you see in the image and the component list.
Identify root causes and contributing factors.

STEP 3 — COMPONENT RISK ASSESSMENT
For each component in "{components}", assess whether it could contribute to the problem
based on its role in the circuit and what is visible in the image.

STEP 4 — SYNTHESIS
Produce specific, actionable findings.

Return ONLY valid JSON. No markdown, no explanation, no text outside the JSON object.
Use exactly this schema:

{{
  "issues": [
    "Specific issue identified — include location in image or component name"
  ],
  "risks": [
    "Risk factor that could cause or worsen the problem"
  ],
  "suggestions": [
    "Concrete, actionable fix or recommendation"
  ],
  "confidence": "High | Medium | Low — one word followed by a brief reason"
}}

Requirements:
- issues: list all identified problems; empty array if none found
- risks: list potential failure modes or hazards; at least 1 even if circuit looks healthy
- suggestions: at least 2 actionable steps the engineer should take
- confidence: reflect image clarity, problem specificity, and component list completeness
- Be specific — mention component names, pin numbers, trace locations where visible
- Do NOT fabricate details not supported by the image or description"""
