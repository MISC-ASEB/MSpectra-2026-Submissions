import os
import requests
from dotenv import load_dotenv

load_dotenv()

API_TOKEN = os.getenv("HF_API_TOKEN")
MODEL_ID = os.getenv("HF_MODEL_ID", "microsoft/Phi-3-mini-4k-instruct")

# Use the new, simpler base URL format
API_URL = f"https://router.huggingface.co/hf-inference/models/{MODEL_ID}"

headers = {
    "Authorization": f"Bearer {API_TOKEN}",
    "Content-Type": "application/json"
}

prompt = "Classify the following file path as one of: critical, normal, low. File path: /documents/important_contract.pdf. Priority:"

payload = {
    "inputs": prompt,
    "parameters": {
        "max_new_tokens": 10,
        "temperature": 0.1,
        "return_full_text": False
    }
}

try:
    response = requests.post(API_URL, headers=headers, json=payload, timeout=30)
    if response.status_code == 200:
        result = response.json()
        if isinstance(result, list) and len(result) > 0:
            answer = result[0].get("generated_text", "").strip()
        elif isinstance(result, dict):
            answer = result.get("generated_text", "").strip()
        else:
            answer = str(result).strip()
        print(f"✅ Test successful! Model response: {answer}")
    else:
        print(f"❌ API Error {response.status_code}: {response.text}")
except Exception as e:
    print(f"❌ Test failed: {e}")