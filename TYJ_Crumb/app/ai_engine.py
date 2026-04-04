# app/ai_engine.py
import os
from groq import Groq
from app.config import Config

# Initialize the Groq client once, to be reused
client = Groq(api_key=Config.GROQ_API_KEY)

def get_priority_with_groq(file_path: str) -> str:
    """
    Get file priority using Groq's fast inference API.
    Falls back to rule-based logic if the API call fails.
    """
    # The prompt remains the same, optimized for the new model
    prompt = f"""You are a backup prioritization AI. Classify the following file path as one of: critical, normal, low.

Rules:
- critical: essential documents, source code, project files, databases, invoices, contracts.
- normal: media, configs, logs, general files.
- low: caches, temporary files, large binaries that rarely change, thumbnails.

Only reply with the word: critical, normal, or low. No explanation. No punctuation.

File path: {file_path}

Priority:"""

    try:
        # Call the Groq API. Using a small, fast, and capable model.
        chat_completion = client.chat.completions.create(
            messages=[
                {
                    "role": "user",
                    "content": prompt,
                }
            ],
            model="llama-3.3-70b-versatile", # A very fast and smart Groq model
            temperature=0.1,                  # Keep it deterministic
            max_tokens=10,
            top_p=0.95,
        )
        
        # Extract and clean the response
        result = chat_completion.choices[0].message.content.strip().lower()
        
        if result in ["critical", "normal", "low"]:
            print(f"✅ Groq API decision for '{file_path}': {result}")
            return result
        else:
            print(f"⚠️ Groq API returned unexpected: '{result}', falling back")
            return fallback_priority(file_path)

    except Exception as e:
        print(f"❌ Groq API error for '{file_path}': {e}")
        return fallback_priority(file_path)


def fallback_priority(file_path: str) -> str:
    """Simple rule-based priority (fallback when API fails or rate limit exceeded)."""
    low_keywords = [".tmp", ".cache", "thumbnails", "__pycache__", "node_modules", ".log"]
    critical_keywords = ["document", "invoice", "contract", "src/", "database", ".sql", ".key", "backup"]
    path_lower = file_path.lower()
    
    if any(kw in path_lower for kw in critical_keywords):
        return "critical"
    if any(kw in path_lower for kw in low_keywords):
        return "low"
    return "normal"