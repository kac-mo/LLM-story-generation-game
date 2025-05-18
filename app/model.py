import httpx
import json
import re
from typing import Type
from pydantic import BaseModel, ValidationError
from fastapi import HTTPException
from config import SYSTEM_PROMPT, TEMPERATURE, MAX_NEW_TOKENS, VLLM_API_URL, MODEL_NAME

def extract_json_from_markdown(text: str) -> str:
    text = text.strip()
    if text.startswith("```"):
        text = re.sub(r"^```(?:json)?\s*|\s*```$", "", text, flags=re.DOTALL).strip()
    return text

def generate(prompt: str, schema: Type[BaseModel]) -> BaseModel:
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

    cleaned = extract_json_from_markdown(raw_text)

    try:
        return schema.model_validate_json(cleaned)
    except ValidationError as e:
        raise HTTPException(status_code=500, detail=f"Invalid JSON output: {e}")
