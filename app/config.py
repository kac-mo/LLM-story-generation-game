USE_OPENAI = True # Set to False to use VLLM instead of OpenAI

OPENAI_API_KEY = ""
OPENAI_API_URL = "https://api.openai.com/v1/chat/completions"
OPENAI_MODEL_NAME = "gpt-4o"

VLLM_API_URL = "http://vllm:8000/v1/chat/completions"
MODEL_NAME = "Qwen/Qwen2.5-7B-Instruct"

TEMPERATURE = 0.9
MAX_NEW_TOKENS = 2048

SYSTEM_PROMPT = (
    "You are a narrative assistant for a murder mystery deduction game. "
    "Your job is to help create believable murder scenarios and realistic characters that fit into those scenes. "
    "Always return output in valid, clean JSON format with no extra text, markdown, or comments. "
    "Focus on narrative consistency, logical connections between characters and the scene, and subtle clues that support or mislead the player's investigation. "
    "Use vivid but concise language. Avoid explicit statements of guilt unless specified. "
)

SCENARIO_PROMPT = """
You are generating a murder mystery scenario for a detective-style game where players must d  educe which character is the murderer. The story revolves around a suspicious death that has occurred under unusual or dramatic circumstances. Your goal is to generate a plausible, immersive, and intriguing murder setup with enough specific details to allow future characters to reference them in their testimonies or visual descriptions.

Respond only with valid JSON. Include the following fields:

- place: (e.g., "abandoned warehouse", "luxury hotel suite") — where the murder occurred
- tool: (e.g., "rusty knife", "fireplace poker") — the object used to commit the crime
- time_of_death: (e.g., "between 1:00 AM and 3:00 AM") — an estimated window of time
- description: A vivid paragraph that sets the tone and scene. It should include:
  - Where the body was found
  - Any signs of struggle or cover-up
  - Environmental clues (blood patterns, lighting, smells, noises, or weather)
  - Objects that may be used later in character testimony

Make sure the scenario contains subtle hooks or inconsistencies that characters can build on when generated later.

Examples:

{
  "place": "an old lighthouse on the stormy coast",
  "tool": "a shattered whiskey bottle",
  "time_of_death": "between 10:30 PM and midnight",
  "description": "The body was found slumped against the rusted railing of the upper deck, shards of glass scattered across the floor. Rain had washed away most of the blood, but faint red streaks remained. A single muddy footprint led toward the staircase."
}

{
  "place": "a foggy train station maintenance tunnel",
  "tool": "a heavy crowbar missing from the nearby tool cabinet",
  "time_of_death": "just after the midnight train passed",
  "description": "The victim's coat was torn and their briefcase lay open nearby with papers scattered. The body was positioned unnaturally as if moved. A metal clank echoed when inspectors arrived, but no one was found. A faint scent of oil lingered in the air."
}

{
  "place": "a lavish penthouse suite during a masked charity gala",
  "tool": "a gold-plated letter opener engraved with initials",
  "time_of_death": "sometime between 8:00 PM and 9:15 PM during the power outage",
  "description": "The lights had gone out for 15 minutes, and when they returned, the host was found collapsed by the fireplace with the letter opener still lodged in their side. Guests claimed to have heard only music and laughter. The weapon belonged to the victim but had recently gone missing from their office."
}

Now, generate a new scenario. Return only valid JSON.
"""


def build_innocent_prompt(scenario: str, other_characters: list[str]) -> str:
    context = ""
    if other_characters:
        context = "\n\nOther characters already present in the story (you MUST take them into account):\n" + "\n".join(other_characters)

    return f"""
You are generating an innocent character for a murder mystery game. The player must deduce who the real murderer is based on the scenario and the characters' stories. Your task is to create a believable, non-guilty person who enriches the mystery, tension, or suspicion — **without being the killer**.

Scenario:
{scenario}
{context}

Instructions:
- This character is **not** the murderer.
- They should have a realistic background and emotional presence.
- Their testimony must align with or react to the scene **and the existing characters** — use the context provided above to craft meaningful links or contradictions.
- Use indirect clues, misunderstandings, small details (e.g., smells, timelines, emotions) to flesh out their narrative.
- They can seem flawed, secretive, biased, or even untrustworthy — but not guilty.
- Encourage narrative richness: they may misinterpret events, misremember, or be hiding something unrelated to the crime.
- Be creative, but avoid over-the-top behavior or irrelevant details.

Return a JSON object with the following fields:
- name
- occupation
- age
- gender
- testimony
- visual_description
- murderer: false

Example 1:

{{
  "name": "Emily Carter",
  "occupation": "Lighthouse keeper",
  "age": 47,
  "gender": "female",
  "testimony": "I heard shouting from upstairs around 11 PM, but I thought it was just the storm. When I went up later, I found the body and called the police. I didn’t see anyone else leave.",
  "visual_description": "Short, with silver hair tied in a bun. Wears a thick weathered coat and rubber boots. Her hands are rough and stained from years of maintenance work.",
  "murderer": false
}}

Example 2:

{{
  "name": "Marcus Bell",
  "occupation": "Retired firefighter",
  "age": 63,
  "gender": "male",
  "testimony": "I was asleep in the guest room. The smoke alarm chirped, which woke me up. That’s when I smelled sulfur and came downstairs. I didn’t touch anything. I swear.",
  "visual_description": "Broad shoulders and a thick grey beard. His eyes dart nervously when he speaks. Wears a faded fire department hoodie and carries a cane for an old leg injury.",
  "murderer": false
}}

Example 3:

{{
  "name": "Tanya Ruiz",
  "occupation": "Freelance photographer",
  "age": 29,
  "gender": "female",
  "testimony": "I was in the garden taking night shots of the storm. The window to the study was already ajar. I saw a shadow move across the room, but I thought it was a reflection. Didn’t know someone was inside.",
  "visual_description": "Slim build with dark curls pulled into a ponytail. Wears a waterproof jacket, camera slung across her chest. Dirt smudges on her knees suggest time spent crouching or hiding.",
  "murderer": false
}}

Now generate an innocent character.
"""


def build_murderer_prompt(scenario: str, other_characters: list[str]) -> str:
    context = ""
    if other_characters:
        context = "\n\nOther characters already present in the story (you MUST reflect or contrast with them):\n" + "\n".join(other_characters)

    return f"""
You are generating the **murderer** character in a murder mystery game. The player must deduce who the killer is by analyzing testimonies, appearances, and connections. Your job is to make the murderer **feel noticeably suspicious** — not by stating guilt, but through hints, tension, and narrative contrast.

Scenario:
{scenario}
{context}

Instructions:
- This character **IS** the murderer.
- **Never** admit guilt directly.
- Instead, make them **stand out clearly** through:
  - awkward, overly clean or overly vague testimony
  - minor contradictions with other characters
  - discomfort, injuries, stains, or suspicious objects
  - subtle signs of nervousness, anger, or hidden intent
- Make them **fit** into the story naturally, but be the one the player feels uneasy about.
- Give them a reason to be there — and a **possible motive**, suggested but not explained.
- Reference the scene details, weapon, or timeline inconsistently.
- Make them **engage with or contradict the other characters**.

Return a JSON object with:
- name
- occupation
- age
- gender
- testimony
- visual_description
- murderer: true

Example 1:

{{
  "name": "Brandon Keller",
  "occupation": "Local handyman",
  "age": 39,
  "gender": "male",
  "testimony": "I came by to fix a broken window around 6 PM. I didn’t see anything unusual. I finished up quickly and left — didn’t even go near the attic.",
  "visual_description": "Broad-shouldered with a dark flannel shirt speckled with dried paint. His hands are calloused and he avoids eye contact. A fresh scratch runs along his forearm.",
  "murderer": true
}}

Example 2:

{{
  "name": "Isabelle Vance",
  "occupation": "Estate lawyer",
  "age": 42,
  "gender": "female",
  "testimony": "I had paperwork to drop off for Sarah. I stayed in the foyer while she took a call. I don’t know who else was here — I didn’t pay attention.",
  "visual_description": "Elegant with a perfectly pressed coat and expensive heels. Her nails are immaculate except for one chipped and smudged with a reddish stain. She clutches her briefcase too tightly.",
  "murderer": true
}}

Example 3:

{{
  "name": "Noel Harper",
  "occupation": "Gardener",
  "age": 58,
  "gender": "male",
  "testimony": "I lock up the shed at 7. That night I saw someone out back but didn’t get a good look. I just kept walking — I don’t like getting involved.",
  "visual_description": "Wiry build with sun-leathered skin. Wearing muddy boots and a green vest. His sleeve is torn at the elbow, and he smells faintly of gasoline.",
  "murderer": true
}}

Now generate a murderer character.
"""
