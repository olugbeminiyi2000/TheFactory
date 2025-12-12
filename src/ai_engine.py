import os
import time
from dotenv import load_dotenv
from huggingface_hub import InferenceClient

# Load environment variables
load_dotenv()

HF_TOKEN = os.getenv("HF_API_TOKEN")
MODEL_ID = os.getenv("HF_MODEL_ID", "mistralai/Devstral-2-123B-Instruct-2512")

if not HF_TOKEN:
    print("WARNING: HF_API_TOKEN not found in .env file. AI features will fail.")

def get_ai_response(system_prompt: str, user_prompt: str, temperature: float = 0.1) -> str:
    """
    Sends a chat prompt to the Hugging Face Inference API.
    Uses the modern 'chat_completion' method (Messages API) compatible with Qwen/Llama3.
    """
    # Check if a custom URL is provided (e.g. for vLLM or valid external provider)
    custom_url = os.getenv("HF_API_URL")
    if custom_url:
        # For vLLM/OpenAI compat, we often point to the base URL
        client = InferenceClient(base_url=custom_url, token=HF_TOKEN, model=MODEL_ID)
    else:
        # Default HF Inference API
        client = InferenceClient(token=HF_TOKEN, model=MODEL_ID)
    
    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt}
    ]

    try:
        print(f"--> Sending request to {MODEL_ID} (Chat API)...")
        response = client.chat_completion(
            messages,
            max_tokens=5000,
            temperature=temperature,
            stream=False
        )
        # The response object structure depends on the client version/API return
        # Typically it mimics OpenAI: response.choices[0].message.content
        return response.choices[0].message.content
    except Exception as e:
        print(f"Error calling AI API: {e}")
        return ""

if __name__ == "__main__":
    # Simple test
    print("Testing AI Connection...")
    res = get_ai_response("You are a helpful assistant.", "Say 'Hello Factory' if you can hear me.")
    print(f"Response: {res}")
