from fastapi import FastAPI
from pydantic import BaseModel
from schemas import Scenario, Character
from model import generate
from config import SCENARIO_PROMPT, build_character_prompt, MODEL_NAME

app = FastAPI()

@app.post("/generate_scenario", response_model=Scenario)
def generate_scenario():
    return generate(SCENARIO_PROMPT)

class CharacterRequest(BaseModel):
    scenario: Scenario

@app.post("/generate_innocent", response_model=Character)
def generate_innocent(data: CharacterRequest):
    scenario_json = data.scenario.model_dump_json()
    prompt = build_character_prompt("innocent", scenario_json, murderer_flag="false")
    return generate(prompt)

@app.post("/generate_murderer", response_model=Character)
def generate_murderer(data: CharacterRequest):
    scenario_json = data.scenario.model_dump_json()
    prompt = build_character_prompt("murderer", scenario_json, murderer_flag="true")
    return generate(prompt)

@app.get("/health")
def health_check():
    return {"status": "ok", "model_backend": "vLLM", "model": MODEL_NAME}
