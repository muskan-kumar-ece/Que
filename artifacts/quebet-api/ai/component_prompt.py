"""
Prompt builder for the Component Helper feature.
Returns a structured prompt that instructs the AI to respond with ONLY valid JSON.
"""


def build_component_prompt(component_name: str) -> str:
    """
    Build a prompt for the AI to return structured component information.

    Args:
        component_name: The raw component name from the user (e.g. "LM7805", "MOSFET")

    Returns:
        A complete prompt string ready to send to the AI.
    """
    return f"""You are a senior electronics engineer and component expert with deep knowledge of
electronic components, their specifications, and practical usage.

A user wants detailed information about the component: **{component_name}**

Your task:
1. Identify what this component is and what it does
2. List its key electrical specifications
3. Suggest practical alternatives or equivalent components
4. Give real-world use cases where this component is commonly used
5. Mention common mistakes or issues engineers face with this component

Return ONLY valid JSON. Do not include any explanation, markdown fences, or text outside the JSON object.
Use this exact schema:

{{
  "name": "{component_name}",
  "type": "Category/type of the component (e.g. Linear Voltage Regulator, NPN Transistor)",
  "function": "One to two sentence explanation of what this component does and how it works",
  "specs": [
    "Spec name: value and unit",
    "Spec name: value and unit"
  ],
  "alternatives": [
    "Part number (brief note on difference)",
    "Part number (brief note on difference)"
  ],
  "use_cases": [
    "Use case description",
    "Use case description"
  ],
  "common_issues": [
    "Common problem or mistake engineers make with this component",
    "Another common problem"
  ]
}}

Requirements:
- Include at least 4 specs, 3 alternatives, 3 use cases, and 2 common issues
- Be specific and technically accurate
- Keep each item concise (one line)
- If the component is unknown or not a real electronics component, set type to "Unknown" and function to explain it is not recognized"""
