import httpx
import json
from config import SYSTEM_PROMPT, TEMPERATURE, MAX_NEW_TOKENS, VLLM_API_URL, MODEL_NAME

def generate(prompt: str) -> dict:
    payload = {
        "model": MODEL_NAME,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": prompt}
        ],
        "temperature": TEMPERATURE,
        "max_tokens": MAX_NEW_TOKENS
    }
    response = httpx.post(VLLM_API_URL, json=payload, timeout=120.0)
    response.raise_for_status()
    raw_text = response.json()["choices"][0]["message"]["content"]
    print("=== RAW TEXT FROM LLM ===")
    print(raw_text)
    return json.loads(raw_text)