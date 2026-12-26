"""Optional LLM helper. Returns None if no key is set or the call fails."""
import os

import requests
from dotenv import load_dotenv

load_dotenv()


def ask_llm(prompt: str):
    key = os.getenv("LLM_API_KEY")
    if not key:
        return None
    try:
        response = requests.post(
            os.getenv("LLM_BASE_URL", "https://api.openai.com/v1").rstrip("/") + "/chat/completions",
            headers={"Authorization": f"Bearer {key}"},
            json={"model": os.getenv("LLM_MODEL", "gpt-4o-mini"),
                  "messages": [{"role": "user", "content": prompt}]},
            timeout=40,
        )
        response.raise_for_status()
        return response.json()["choices"][0]["message"]["content"]
    except Exception as error:  # fall back to rule-based mode
        print("LLM call failed:", error)
        return None
