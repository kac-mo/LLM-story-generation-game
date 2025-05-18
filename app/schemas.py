from pydantic import BaseModel

class Scenario(BaseModel):
    place: str
    tool: str
    time_of_death: str
    description: str

class Character(BaseModel):
    name: str
    occupation: str
    age: int
    gender: str
    testimony: str
    visual_description: str
    murderer: bool
