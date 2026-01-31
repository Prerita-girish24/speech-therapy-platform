import json
import re

def extract_json_from_llm(text: str) -> dict:
    """
    Extract valid JSON from an LLM response that may contain
    markdown fences or extra text.
    """
    # Remove ```json ... ``` wrappers
    cleaned = re.sub(r"```json|```", "", text, flags=re.IGNORECASE).strip()

    # Try direct JSON parse
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        pass

    # Fallback: extract first JSON object found
    match = re.search(r"\{[\s\S]*\}", cleaned)
    if match:
        return json.loads(match.group())

    raise ValueError("No valid JSON found in LLM response")
