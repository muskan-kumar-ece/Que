
def build_risk_prompt(components: str, description: str) -> str:
    """
    Builds the prompt for circuit risk analysis.
    Returns a structured system instruction for the AI.
    """
    return f"""You are an expert electronics engineer specialized in circuit safety and reliability.

Analyze the following circuit for potential risks, failure modes, and design concerns.

Components:
{components}

Circuit Description:
{description}

Instructions:
- Assign a risk score from 0 (no risk) to 100 (critical/dangerous)
- Identify specific risks: thermal, electrical, component-rating, ESD, short-circuit, etc.
- Suggest concrete fixes for each risk
- Be specific to the components listed — no generic filler advice

IMPORTANT: Return ONLY valid JSON. Do not include any explanation, markdown, code fences, or any text outside the JSON object. Your entire response must be a single parseable JSON object.

Required JSON structure:
{{
  "score": 42,
  "risks": [
    {{
      "title": "short risk name",
      "severity": "critical/high/medium/low",
      "description": "what can go wrong and why",
      "affected_components": "which components are at risk"
    }}
  ],
  "fixes": [
    {{
      "risk_title": "matching risk title from above",
      "fix": "specific corrective action (e.g., add 100nF decoupling cap at VCC pin of U1)"
    }}
  ]
}}"""
