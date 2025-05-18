VLLM_API_URL = "http://vllm:8000/v1/chat/completions"
MODEL_NAME = "Qwen/Qwen2.5-1.5B-Instruct"
SYSTEM_PROMPT = "You are a helpful assistant for a murder mystery game. Always return valid JSON."
TEMPERATURE = 0.9
MAX_NEW_TOKENS = 512

SCENARIO_PROMPT = """
You are generating a murder mystery scenario for a detective game. Your task is to create a plausible, intriguing setup involving a murder. Fill out the following fields in valid JSON format:

- place (e.g., "abandoned warehouse", "luxury hotel suite")
- tool (e.g., "rusty knife", "fireplace poker")
- time_of_death (e.g., "between 1:00 AM and 3:00 AM")
- description (a detailed paragraph describing the scene, environment, and any unusual signs)

Example:

{
  "place": "an old lighthouse on the stormy coast",
  "tool": "a shattered whiskey bottle",
  "time_of_death": "between 10:30 PM and midnight",
  "description": "The body was found slumped against the rusted railing of the upper deck, shards of glass scattered across the floor. Rain had washed away most of the blood, but faint red streaks remained. A single muddy footprint led toward the staircase."
}

Now generate a new scenario. Return only valid JSON.
"""

def build_character_prompt(role: str, scenario: str, murderer_flag: str) -> str:
    return f"""
You are generating a {role} character for a murder mystery game. Use the scenario below to make sure the character fits logically into the story. Return only valid JSON with the following fields:
- name
- occupation
- age
- gender
- testimony
- visual_description
- murderer: {murderer_flag}

Scenario:
{scenario}

Example for role="innocent", murderer_flag="false":

{{
  "name": "Emily Carter",
  "occupation": "Lighthouse keeper",
  "age": 47,
  "gender": "female",
  "testimony": "I heard shouting from upstairs around 11 PM, but I thought it was just the storm. When I went up later, I found the body and called the police.",
  "visual_description": "Short, with silver hair tied in a bun. Wears a thick weathered coat and rubber boots. Her hands are rough and stained from years of maintenance work.",
  "murderer": false
}}

Example for role="murderer", murderer_flag="true":

{{
  "name": "Derek Holt",
  "occupation": "Freelance journalist",
  "age": 35,
  "gender": "male",
  "testimony": "I was staying at the lighthouse overnight for an article. I didn’t hear anything unusual until the sirens came.",
  "visual_description": "Tall and lanky with unkempt brown hair. Wearing a damp hoodie and jeans. Nervous demeanor with a bruised knuckle on his right hand.",
  "murderer": true
}}

Now generate a {role} character.
"""



