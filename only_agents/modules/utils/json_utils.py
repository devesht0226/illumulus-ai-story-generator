import re
import json

def robust_json_loads(text: str) -> dict:
    """
    Safely parses a JSON string from LLM output. Handles:
    - Markdown code fences
    - Leading/trailing garbage text
    - Trailing commas
    """
    if not isinstance(text, str):
        raise TypeError(f"Expected a string for JSON parsing, but got {type(text)}")

    # Try to extract JSON inside code block
    match = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", text, re.DOTALL | re.IGNORECASE)
    if match:
        json_str = match.group(1)
    else:
        # Attempt fallback
        start = text.find('{')
        end = text.rfind('}')
        if start != -1 and end != -1 and end > start:
            json_str = text[start:end + 1]
        else:
            raise json.JSONDecodeError("No valid JSON object found in text.", text, 0)

    # Clean trailing commas
    json_str = re.sub(r",\s*([\}\]])", r"\1", json_str)

    return json.loads(json_str)
