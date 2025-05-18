VLLM_API_URL = "http://vllm:8000/v1/chat/completions"
MODEL_NAME = "Qwen/Qwen2.5-1.5B-Instruct"
SYSTEM_PROMPT = "You are a helpful assistant for a murder mystery game. Always return valid JSON."
TEMPERATURE = 0.9
MAX_NEW_TOKENS = 2048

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

def build_innocent_prompt(scenario: str, other_characters: list[str]) -> str:
    context = ""
    if other_characters:
        context = "\n\nPreviously generated characters:\n" + "\n".join(other_characters)

    return f"""
You are generating an innocent character for a murder mystery game. Use the scenario below and consider other existing characters to ensure logical connections.

Scenario:
{scenario}
{context}

Instructions:
- This character is NOT the murderer.
- Their testimony should be believable and align with the scene or with other characters' stories.
- Add subtle details that provide narrative value: a partial alibi, an observation, or something that hints at tension or confusion.
- They may support, contradict, or conflict with other characters, but must remain innocent.

Return a JSON object with:
- name
- occupation
- age
- gender
- testimony
- visual_description
- murderer: false

Example:

{{
  "name": "Emily Carter",
  "occupation": "Lighthouse keeper",
  "age": 47,
  "gender": "female",
  "testimony": "I heard shouting from upstairs around 11 PM, but I thought it was just the storm. When I went up later, I found the body and called the police.",
  "visual_description": "Short, with silver hair tied in a bun. Wears a thick weathered coat and rubber boots. Her hands are rough and stained from years of maintenance work.",
  "murderer": false
}}

Now generate an innocent character.
"""

def build_murderer_prompt(scenario: str, other_characters: list[str]) -> str:
    context = ""
    if other_characters:
        context = "\n\nPreviously generated characters:\n" + "\n".join(other_characters)

    return f"""
You are generating a murderer character for a murder mystery game. Use the scenario below and consider other existing characters to ensure logical connections.

Scenario:
{scenario}
{context}

Instructions:
- This character IS the murderer.
- Make them stand out subtly: give them a vague or overly perfect testimony, suspicious injuries, odd behavior, or unexplained links to the weapon, location, or time of death.
- Don't say they're guilty outright — let it show in the gaps, contradictions, or things left unsaid.
- This character should be believable, not cartoonishly evil.

Return a JSON object with:
- name
- occupation
- age
- gender
- testimony
- visual_description
- murderer: true

Example:

{{
  "name": "Brandon Keller",
  "occupation": "Local handyman",
  "age": 39,
  "gender": "male",
  "testimony": "I came by to fix a broken window around 6 PM. I didn’t see anything unusual. I finished up quickly and left — didn’t even go near the attic.",
  "visual_description": "Broad-shouldered with a dark flannel shirt speckled with dried paint. His hands are calloused and he avoids eye contact. A fresh scratch runs along his forearm.",
  "murderer": true
}}

Now generate a murderer character.
"""

