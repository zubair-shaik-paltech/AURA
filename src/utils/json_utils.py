import re
import json

def extract_json(text: str):
    match = re.search(r"(\{[\s\S]*\}|\[[\s\S]*\])", text)
    if not match:
        raise ValueError("No JSON found in LLM response")

    json_str = match.group(0)
    return json.loads(json_str)
