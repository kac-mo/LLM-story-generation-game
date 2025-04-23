from fastapi import FastAPI
from pydantic import BaseModel
from model import generate_from_vllm

app = FastAPI()

class PromptRequest(BaseModel):
    prompt: str

@app.post("/generate")
def generate_text(req: PromptRequest):
    output = generate_from_vllm(req.prompt)
    return {"response": output}

@app.get("/health")
def health_check():
    return {"status": "ok", "model_backend": "vLLM", "model": "Qwen/Qwen2.5-1.5B-Instruct"}
