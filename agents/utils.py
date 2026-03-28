import json
import re

def extract_json(text: str) -> dict:
    try:
        return json.loads(text)
    except:
        pass
    match = re.search(r'\{.*\}', text, re.DOTALL)
    if match:
        try:
            return json.loads(match.group(0))
        except:
            pass
    return {}
