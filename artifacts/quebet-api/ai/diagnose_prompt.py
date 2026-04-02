
def build_diagnose_prompt(problem: str, components: str, description: str) -> str:
    """
    Builds the prompt for circuit diagnosis.
    Returns a detailed system instruction for the AI.
    """
    return f"""You are an expert electronics engineer with 20+ years of field experience.

Your task is to diagnose why a circuit is not working.

User Problem:
{problem}

Components:
{components}

Circuit Description:
{description}

Instructions:
- Identify the most likely causes of failure
- Rank them from most likely to least likely
- Suggest specific checks using tools like multimeter, oscilloscope, or logic analyzer
- Avoid generic advice — be precise and component-specific

IMPORTANT: Return ONLY valid JSON. Do not include any explanation, markdown, code fences, or any text outside the JSON object. Your entire response must be a single parseable JSON object.

Required JSON structure:
{{
  "issues": [
    {{
      "title": "short name of the issue",
      "explanation": "detailed explanation of why this is likely the cause",
      "likelihood": "high"
    }}
  ],
  "checks": [
    {{
      "step": "specific action to take (e.g., measure voltage across C1 with multimeter)",
      "expected_result": "what a healthy circuit should show (e.g., 3.3V ±5%)"
    }}
  ],
  "confidence": "high/medium/low — one sentence explaining your confidence level"
}}"""
