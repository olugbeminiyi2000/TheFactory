import os
from dotenv import load_dotenv
from huggingface_hub import InferenceClient

load_dotenv()
if "HF_TOKEN" not in os.environ and "HF_API_TOKEN" in os.environ:
    os.environ["HF_TOKEN"] = os.environ["HF_API_TOKEN"]

client = InferenceClient(
    api_key=os.environ["HF_TOKEN"],
)

try:
    print("Attempting connection to: Qwen/Qwen3-Coder-480B-A35B-Instruct-FP8")
    completion = client.chat.completions.create(
        model="Qwen/Qwen3-Coder-480B-A35B-Instruct-FP8",
        messages=[
            {
                "role": "user",
                "content": "What is the capital of France?"
            }
        ],
    )
    print(completion.choices[0].message)
except Exception as e:
    print(f"FAILED: {e}")
