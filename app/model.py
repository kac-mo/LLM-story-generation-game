import httpx
from config import SYSTEM_PROMPT, MAX_NEW_TOKENS, TEMPERATURE

def generate_from_vllm(prompt: str) -> str:
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": prompt}
    ]
    payload = {
        "model": "Qwen/Qwen2.5-7B-Instruct",
        "messages": messages,
        "max_tokens": MAX_NEW_TOKENS,
        "temperature": TEMPERATURE
    }

    response = httpx.post("http://vllm:8000/v1/chat/completions", json=payload)
    response.raise_for_status()

    return response.json()["choices"][0]["message"]["content"]
