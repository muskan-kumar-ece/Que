
def build_debug_prompt(problem: str, issues: str) -> str:
    """
    Builds the prompt for generating a step-by-step debug guide.
    Returns a structured system instruction for the AI.
    """
    return f"""You are an expert electronics engineer creating a hands-on debugging guide.

Problem Being Debugged:
{problem}

Known or Suspected Issues:
{issues}

Instructions:
- Create a clear, ordered debugging sequence an engineer can follow on the bench
- Each step should be actionable: specify the tool, the test point, and what to look for
- Start with safe, non-invasive checks before destructive or powered tests
- Include pass/fail criteria for each step
- If a step fails, indicate what it means and what to check next

IMPORTANT: Return ONLY valid JSON. Do not include any explanation, markdown, code fences, or any text outside the JSON object. Your entire response must be a single parseable JSON object.

Required JSON structure:
{{
  "title": "Debug Guide: <brief circuit name>",
  "estimated_time": "e.g., 30-60 minutes",
  "tools_needed": ["multimeter", "oscilloscope", "etc."],
  "steps": [
    {{
      "step_number": 1,
      "action": "specific bench action to perform",
      "tool": "tool to use for this step",
      "test_point": "exact node, pin, or component to probe",
      "expected": "what you should see if the circuit is healthy",
      "if_fail": "what it means and what to check next"
    }}
  ],
  "summary": "one-paragraph plain-English summary of the debug strategy"
}}"""
