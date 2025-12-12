import re
import json

def extract_code_v1(text: str) -> str:
    # Current implementation simulation
    try:
        json.loads(text)
        return text
    except: pass
    try:
        parts = text.split("```")
        if len(parts) >= 3:
            block = parts[1]
            lines = block.split('\n')
            if lines and lines[0].strip().lower() in ["python", "json", "html", "js", "css"]:
                    block = "\n".join(lines[1:])
            return block.strip()
    except: pass
    match = re.search(r"```(?:\w+)?\s*\n(.*?)```", text, re.DOTALL)
    if match: return match.group(1).strip()
    return text.strip()

def extract_code_v2(text: str) -> str:
    # PROPOSED IMPLEMENTATION
    text = text.strip()
    
    # 1. Try Markdown Fences (Standard)
    # Regex is safer than split for capturing the *last* block or multiple blocks, 
    # but let's stick to "first block" logic for now.
    pattern = r"```(?:\w+)?\s*\n(.*?)\s*```"
    matches = re.findall(pattern, text, re.DOTALL)
    if matches:
        # Return the largest block? Or the first?
        # Usually the code is the largest block.
        return max(matches, key=len).strip()

    # 2. JSON Fallback
    try:
        json.loads(text)
        return text
    except: pass

    # 3. Heuristic Header Removal (The User's Issue)
    lines = text.split('\n')
    if len(lines) > 0:
        first_line = lines[0].strip().lower()
        # If the first line is just a language name, strip it
        if first_line in ["python", "json", "html", "css", "javascript", "js", "bash", "sh"]:
            return "\n".join(lines[1:]).strip()
            
    # 4. Fallback: Return as is
    return text

# TEST CASES
cases = [
    {
        "name": "Standard Markdown",
        "input": "Here is the code:\n```python\nimport os\nprint('hello')\n```",
        "expected": "import os\nprint('hello')"
    },
    {
        "name": "No Fences, Just Header",
        "input": "python\nimport os\nprint('hello')",
        "expected": "import os\nprint('hello')"
    },
    {
        "name": "Raw Code",
        "input": "import os\nprint('hello')",
        "expected": "import os\nprint('hello')"
    },
    {
        "name": "JSON Object",
        "input": "{ \"foo\": \"bar\" }",
        "expected": "{ \"foo\": \"bar\" }"
    }
]

print("--- Testing V1 (Current) ---")
for c in cases:
    res = extract_code_v1(c['input'])
    status = "PASS" if res == c['expected'] else f"FAIL (Got: {res!r})"
    print(f"Case '{c['name']}': {status}")

print("\n--- Testing V2 (Proposed) ---")
for c in cases:
    res = extract_code_v2(c['input'])
    status = "PASS" if res == c['expected'] else f"FAIL (Got: {res!r})"
    print(f"Case '{c['name']}': {status}")
