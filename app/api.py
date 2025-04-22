from fastapi import FastAPI
from pydantic import BaseModel
from app.model import model_instance

app = FastAPI()

class PromptRequest(BaseModel):
    prompt: str

@app.post("/generate")
def generate_text(req: PromptRequest):
    output = model_instance.generate(req.prompt)
    return {"response": output}

@app.get("/health")
def health_check():
    return {"status": "ok", "model_loaded": model_instance is not None}
