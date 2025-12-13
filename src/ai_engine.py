import os
import time
from dotenv import load_dotenv
from huggingface_hub import InferenceClient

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
    
    # Initialize client with api_key as requested
    if custom_url:
        client = InferenceClient(base_url=custom_url, api_key=HF_TOKEN)
    else:
        client = InferenceClient(api_key=HF_TOKEN)
    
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
            max_tokens=6000, # Increased specifically for large coding tasks
            stream=False
        )
        
        # Access response as shown in snippet (adjusted to return content string)
        # User snippet: print(completion.choices[0].message) -> This implies message object
        # We need to return str
        return completion.choices[0].message.content
    except Exception as e:
        print(f"Error calling AI API: {e}")
        return ""

if __name__ == "__main__":
    # Simple test
    print("Testing AI Connection...")
    res = get_ai_response("You are a helpful assistant.", "What is the capital of France?")
    print(f"Response: {res}")
