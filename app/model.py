import openai
import httpx
import re
from typing import Type
from pydantic import BaseModel, ValidationError
from fastapi import HTTPException
from config import (
    USE_OPENAI,
    OPENAI_API_KEY,
    OPENAI_MODEL_NAME,
    SYSTEM_PROMPT,
    TEMPERATURE,
    MAX_NEW_TOKENS,
    VLLM_API_URL,
    MODEL_NAME
)

openai_client = openai.OpenAI(api_key=OPENAI_API_KEY) if USE_OPENAI else None


def extract_json_from_markdown(text: str) -> str:
    text = text.strip()
    if text.startswith("```"):
        text = re.sub(r"^```(?:json)?\s*|\s*```$", "", text, flags=re.DOTALL).strip()
    return text


def generate(prompt: str, schema: Type[BaseModel]) -> BaseModel:
    try:
        if USE_OPENAI:
            response = openai_client.chat.completions.create(
                model=OPENAI_MODEL_NAME,
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": prompt}
                ],
                temperature=TEMPERATURE,
                max_tokens=MAX_NEW_TOKENS
            )
            raw_text = response.choices[0].message.content
        else:
            payload = {
                "model": MODEL_NAME,
                "messages": [
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": prompt}
                ],
                "temperature": TEMPERATURE,
                "max_tokens": MAX_NEW_TOKENS
            }
            res = httpx.post(VLLM_API_URL, json=payload, timeout=120.0)
            res.raise_for_status()
            raw_text = res.json()["choices"][0]["message"]["content"]

        print("=== RAW TEXT FROM LLM ===")
        print(raw_text)

        cleaned = extract_json_from_markdown(raw_text)
        return schema.model_validate_json(cleaned)

    except ValidationError as e:
        raise HTTPException(status_code=500, detail=f"Invalid JSON output: {e}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Generation failed: {str(e)}")
