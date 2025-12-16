import os
import time
import logging
from dotenv import load_dotenv
from huggingface_hub import InferenceClient

# Configure logging
logging.basicConfig(filename='ai_errors.log', level=logging.ERROR, 
                    format='%(asctime)s - %(levelname)s - %(message)s')

# Load environment variables
load_dotenv()

# Use HF_API_TOKEN as expected by the rest of the app, even if user snippet said HF_TOKEN
HF_TOKEN = os.getenv("HF_API_TOKEN")
# Update default model to the requested Qwen3 Coder
MODEL_ID = os.getenv("HF_MODEL_ID", "Qwen/Qwen3-Coder-480B-A35B-Instruct:novita")

if not HF_TOKEN:
    print("WARNING: HF_API_TOKEN not found in .env file. AI features will fail.")

def get_ai_response(system_prompt: str, user_prompt: str, temperature: float = 0.1) -> str:
    """
    Sends a chat prompt to the Hugging Face Inference API.
    Uses the OpenAI-compatible client.chat.completions.create syntax.
    """
    custom_url = os.getenv("HF_API_URL")
    
    # Ensure the token is set in the environment for the client to pick up reliably
    if HF_TOKEN:
        os.environ["HF_TOKEN"] = HF_TOKEN

    # Initialize client with token (prefer 'token' over 'api_key')
    if custom_url:
        client = InferenceClient(base_url=custom_url, token=HF_TOKEN)
    else:
        client = InferenceClient(token=HF_TOKEN)
    
    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt}
    ]

    try:
        print(f"--> Sending request to {MODEL_ID} (Chat API)...")
        # Use the requested syntax
        completion = client.chat.completions.create(
            model=MODEL_ID,
            messages=messages,
            temperature=temperature,
            max_tokens=32768, 
            stream=False
        )
        
        return completion.choices[0].message.content
    except Exception as e:
        error_msg = f"Error calling AI API: {e}"
        print(error_msg)
        logging.error(error_msg, exc_info=True)
        return ""

if __name__ == "__main__":
    # Simple test
    print("Testing AI Connection...")
    res = get_ai_response("You are a helpful assistant.", "What is the capital of France?")
    print(f"Response: {res}")
