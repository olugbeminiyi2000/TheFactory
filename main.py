import os
import sys
import time

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), "src"))

try:
    from dotenv import load_dotenv
except ImportError:
    print("[!] Error: 'python-dotenv' not found. Please run in the virtual environment where dependencies are installed.")
    sys.exit(1)

from architect import run_architect
from engineer import Engineer

def main():
    print("==========================================")
    print("🏭 Welcome to The ERP Factory 🏭")
    print("==========================================")
    
    # 1. Environment Setup
    load_dotenv()
    if not os.getenv("HF_API_TOKEN"):
        print("[!] HF_API_TOKEN not found in .env")
        token = input("Please enter your Hugging Face API Token: ").strip()
        if token:
            with open(".env", "a") as f:
                f.write(f"\nHF_API_TOKEN={token}\n")
            os.environ["HF_API_TOKEN"] = token
            print("[+] Token saved to .env")
        else:
            print("[!] No token provided. Exiting.")
            return

    # 2. Workspace Selection
    print("\nSelect Workspace:")
    workspaces_dir = os.path.join(os.path.dirname(__file__), "workspaces")
    os.makedirs(workspaces_dir, exist_ok=True)
    
    existing = [d for d in os.listdir(workspaces_dir) if os.path.isdir(os.path.join(workspaces_dir, d))]
    
    for i, ws in enumerate(existing):
        print(f"{i+1}. {ws}")
    print(f"{len(existing)+1}. [NEW WORKSPACE]")
    
    choice = input("Choice: ").strip()
    
    workspace_name = ""
    if choice.isdigit() and 1 <= int(choice) <= len(existing):
        workspace_name = existing[int(choice)-1]
    else:
        workspace_name = input("Enter new workspace name (e.g., custom_erp): ").strip()
        if not workspace_name:
            print("[!] Invalid name.")
            return

    workspace_path = os.path.join(workspaces_dir, workspace_name)
    os.makedirs(workspace_path, exist_ok=True)
    
    # Set context for Architect
    os.environ["TARGET_WORKSPACE"] = workspace_path
    print(f"\n[+] Active Workspace: {workspace_name}")

    # 3. Main Loop
    while True:
        print("\n" + "-"*30)
        user_input = input("USER REQUEST (or 'exit', 'build'): ").strip()
        
        if user_input.lower() in ["exit", "quit"]:
            break
            
        if user_input.lower() == "build":
            # Just run engineer
            print("\n[Running Engineer...]")
            engineer = Engineer(workspace_path)
            engineer.run()
            continue

        # Run Architect
        print("\n[Running Architect...]")
        blueprint = run_architect(user_input)
        
        if blueprint:
            # Run Engineer if blueprint changed
            print("\n[Running Engineer...]")
            engineer = Engineer(workspace_path)
            engineer.run()
        else:
            print("[-] Architect failed to update blueprint.")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nGoodbye!")
