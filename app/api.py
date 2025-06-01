from fastapi import FastAPI
import json
from schemas import Scenario, Character, CharacterRequest
from model import generate
from config import SCENARIO_PROMPT, MODEL_NAME, build_innocent_prompt, build_murderer_prompt

app = FastAPI()

@app.post("/generate_scenario", response_model=Scenario)
def generate_scenario():
    return generate(SCENARIO_PROMPT, Scenario)

@app.post("/generate_innocent", response_model=Character)
def generate_innocent(data: CharacterRequest):
    scenario_json = data.scenario.model_dump()
    others = [c.model_dump() for c in data.other_characters or []]
    prompt = build_innocent_prompt(json.dumps(scenario_json), [json.dumps(o) for o in others])
    return generate(prompt, Character)

@app.post("/generate_murderer", response_model=Character)
def generate_murderer(data: CharacterRequest):
    scenario_json = data.scenario.model_dump()
    others = [c.model_dump() for c in data.other_characters or []]
    prompt = build_murderer_prompt(json.dumps(scenario_json), [json.dumps(o) for o in others])
    return generate(prompt, Character)


@app.get("/health")
def health_check():
    return {"status": "ok", "model_backend": "vLLM", "model": MODEL_NAME}
