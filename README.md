# mAIstery - Murder Mystery Game with LLM

mAIstery is an interactive detective game where players must deduce who the murderer is from a cast of procedurally generated characters. The game uses Large Language Models (LLMs) to create unique murder scenarios, suspects, and clues each time you play.

## Project Structure

The project consists of two main components:

### Backend API

Located in the root directory and `app/` folder:
- `app/api.py` - FastAPI endpoints for scenario and character generation
- `app/model.py` - Integration with language models (OpenAI or local vLLM)
- `app/config.py` - Configuration settings for the API and model parameters
- `app/schemas.py` - Pydantic data models for the API

### vLLM Model Server

Located in the `vllm/` folder:
- `vllm/Dockerfile` - Container setup for the vLLM inference server
- `vllm/entrypoint.sh` - Script to launch the model with proper parameters

### Game Client

Located in the `llm-game/` folder (Godot Engine project):
- Main scenes:
  - `main_menu.tscn` - Entry point of the game
  - `api_testing.tscn` - Interface for generating new game content
  - `character_screen.tscn` - Interface for examining characters and making your guess
- Core scripts:
  - `api_interaction.cs` - Handles API requests to generate game content
  - `CharacterScreen.cs` - Manages the character investigation interface
  - `GlobalState.gd` - Stores game state across scenes

## How to Run the Game

### Prerequisites

1. [Docker](https://www.docker.com/get-started/) and [Docker Compose](https://docs.docker.com/compose/install/)
2. [Godot Engine 4.x](https://godotengine.org/download) with .NET support
3. A GPU with at least 8GB VRAM (for local model inference) or an OpenAI API key

### Setup and Run

#### Backend Setup

1. Configure the model:
   - To use OpenAI: Edit `app/config.py` and set `USE_OPENAI = True` with your API key
   - To use local model: Set `USE_OPENAI = False` to use the vLLM container

2. Start the backend services: `docker-compose up -d`

This starts both the vLLM model server and the API service.

#### Game Setup

1. Open the Godot project: `cd llm-game/ godot project.godot`

Or open the project using the Godot editor.

2. Run the game from the Godot editor or build it for your platform.

## Gameplay

1. From the main menu, click "Start Game"
2. Select the number of characters to generate (5-10)
3. Wait for the characters and scenario to be generated
4. Examine each character by using the navigation buttons or number buttons
5. View the scenario details with the "Scenario" button
6. Make your guess about who the murderer is using the "Guess" button
7. If you're correct, you win! If not, try again.

