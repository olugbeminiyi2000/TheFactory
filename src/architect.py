import json
import os
import sys
from typing import Dict, Any
from src.ai_engine import get_ai_response

# Paths
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TARGET_WORKSPACE = os.environ.get("TARGET_WORKSPACE")

if TARGET_WORKSPACE:
    BLUEPRINT_PATH = os.path.join(TARGET_WORKSPACE, "blueprint.json")
else:
    BLUEPRINT_PATH = os.path.join(BASE_DIR, "workspaces", "blueprint.json")

PROMPT_PATH = os.path.join(BASE_DIR, "prompts", "architect_system.txt")
SCHEMA_PATH = os.path.join(BASE_DIR, "spec", "blueprint_schema.json")

def load_file(path: str) -> str:
    if not os.path.exists(path):
        return ""
    with open(path, "r", encoding="utf-8") as f:
        return f.read()

def save_blueprint(data: Dict[str, Any]):
    os.makedirs(os.path.dirname(BLUEPRINT_PATH), exist_ok=True)
    with open(BLUEPRINT_PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)

def run_architect(user_request: str):
    print(f"[*] Architect received request: '{user_request}'")

    # 1. Load Context
    system_prompt_template = load_file(PROMPT_PATH)
    schema_text = load_file(SCHEMA_PATH)
    current_blueprint = load_file(BLUEPRINT_PATH)
    
    if not current_blueprint:
        current_blueprint = "{ \"project_name\": \"My ERP\", \"version\": \"1.0.0\", \"modules\": [] }"
    
    # 2. Construct Prompt
    # We inject the Schema into the System Prompt so the AI knows the Rules.
    system_prompt = f"{system_prompt_template}\n\nSTRICT JSON SCHEMA:\n```json\n{schema_text}\n```"

    full_prompt = (
        f"Here is the CURRENT BLUEPRINT (JSON):\n"
        f"```json\n{current_blueprint}\n```\n\n"
        f"USER REQUEST: {user_request}\n\n"
        f"Output the FULLY UPDATED BLUEPRINT JSON. Valid JSON only."
    )

    # 3. Call AI
    ai_raw_response = get_ai_response(system_prompt, full_prompt, temperature=0.2)
    
    # 4. Clean & Parse JSON
    # AI often wraps code in ```json ... ```. We need to strip that.
    clean_json = ai_raw_response.replace("```json", "").replace("```", "").strip()
    
    try:
        new_blueprint = json.loads(clean_json)
        
        # VALIDATION
        try:
            from jsonschema import validate, ValidationError
            schema = json.loads(schema_text)
            validate(instance=new_blueprint, schema=schema)
            print("[+] Blueprint validated against schema successfully.")
        except ImportError:
            print("[!] jsonschema library not found. Skipping strict validation.")
        except ValidationError as e:
            print(f"[-] Blueprint Verification Failed: {e.message}")
            return None
        except json.JSONDecodeError as e:
            print(f"[-] Schema file is invalid JSON: {e}")
            return None

        save_blueprint(new_blueprint)
        print("[+] Blueprint updated successfully!")
        return new_blueprint
    except json.JSONDecodeError as e:
        print(f"[-] AI Generation failed. Invalid JSON.\nRaw output: {ai_raw_response[:200]}...")
        return None

if __name__ == "__main__":
    if len(sys.argv) > 1:
        run_architect(sys.argv[1])
    else:
        # Default test
        run_architect("Create a CRM module with a Customer model (name, email) and a Deal model (amount, stage).")
