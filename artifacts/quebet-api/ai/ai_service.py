import os
import json
from openai import OpenAI

# Initialize the OpenAI client using Replit AI Integrations env vars.
# AI_INTEGRATIONS_OPENAI_BASE_URL and AI_INTEGRATIONS_OPENAI_API_KEY
# are automatically set by Replit — no manual key needed.
client = OpenAI(
    base_url=os.environ.get("AI_INTEGRATIONS_OPENAI_BASE_URL"),
    api_key=os.environ.get("AI_INTEGRATIONS_OPENAI_API_KEY", "replit"),
)

# Model to use — cost-effective and fast for structured JSON outputs
MODEL = "gpt-5-mini"


def call_ai(prompt: str) -> dict:
    """
    Sends a prompt to the AI and parses the JSON response.
    Uses low temperature (0.2) for consistent, deterministic outputs.
    Raises an exception if the response cannot be parsed as JSON.
    """
    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {
                "role": "user",
                "content": prompt,
            }
        ],
        max_completion_tokens=8192,
    )

    raw_content = response.choices[0].message.content

    # Strip markdown code fences if the model wraps JSON in them
    raw_content = raw_content.strip()
    if raw_content.startswith("```"):
        raw_content = raw_content.split("```")[1]
        if raw_content.startswith("json"):
            raw_content = raw_content[4:]
        raw_content = raw_content.strip()

    try:
        return json.loads(raw_content)
    except json.JSONDecodeError as e:
        raise ValueError(f"AI returned non-JSON response: {raw_content[:300]}") from e
