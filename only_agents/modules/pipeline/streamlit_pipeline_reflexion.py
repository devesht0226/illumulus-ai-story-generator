import os
import json
import asyncio
import sys
import time
from dotenv import load_dotenv

# Load environment variables
load_dotenv()
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), os.pardir, os.pardir))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

# Set working directory to only_agents for proper config file resolution
only_agents_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), os.pardir, os.pardir))
original_cwd = os.getcwd()
os.chdir(only_agents_dir)

# Import modules
from modules.clients.llm_client import LLMClient
from modules.agents.background.background_agent import BackgroundAgent
from modules.agents.persona.persona_agent import PersonaAgent
from modules.agents.outline.outline_agent import OutlineAgent
from modules.agents.narrative.narrative_agent import NarrativeAgent
from modules.agents.reflexion.reflexion_agent import ReflexionAgent

# Initialize agents with explicit config path
config_path = os.path.join(only_agents_dir, "configs", "api_config.yml")
client = LLMClient(config_path=config_path)
background_agent = BackgroundAgent(client)
persona_agent = PersonaAgent(client)
outline_agent = OutlineAgent(client)
narrative_agent = NarrativeAgent(client)
reflexion_agent = ReflexionAgent(client)

# Restore original working directory
os.chdir(original_cwd)

# Main pipeline function for Streamlit
async def run_stepwise_story_pipeline(idea, genre, tone, audience, character_name, age, emotion, uploaded_background, uploaded_personas,
                                       human_feedback_text, max_tokens, temperature, top_p, freq_penalty, pres_penalty):
    # Build character preferences list
    character_prefs = []
    if character_name:
        character_prefs.append(f"Name: {character_name}")
    if age:
        character_prefs.append(f"Age: {age}")
    if emotion:
        character_prefs.append(f"Emotion: {emotion}")

    context_prefix = (
        f"Genre: {genre}\nTone: {tone}\nAudience: {audience}\nIdea: {idea}\n\n"
        f"Generation Settings:\n"
        f"max_tokens={max_tokens}, temperature={temperature}, top_p={top_p}, "
        f"frequency_penalty={freq_penalty}, presence_penalty={pres_penalty}\n\n"
        f"Character Preferences:\n{chr(10).join(character_prefs)}"
    )
    timings = {}
    errors = []

    try:
        t0 = time.time()
        background_task = asyncio.create_task(asyncio.to_thread(background_agent.generate_background, context_prefix))
        personas_task = asyncio.create_task(asyncio.to_thread(persona_agent.generate_personas, idea, character_prefs))
        outline = await asyncio.to_thread(outline_agent.generate_outline, context_prefix)
        timings["Outline"] = time.time() - t0

        t1 = time.time()
        background = uploaded_background if uploaded_background else await background_task
        personas = uploaded_personas if uploaded_personas else await personas_task
        timings["Background/Personas"] = time.time() - t1

        t2 = time.time()
        draft = await asyncio.to_thread(narrative_agent.generate, background, personas, outline)
        timings["Drafting"] = time.time() - t2

        t3 = time.time()
        improved = await asyncio.to_thread(reflexion_agent.improve_story, draft, human_feedback=human_feedback_text)
        timings["Reflexion"] = time.time() - t3

        # Always write to only_agents/final_story.json
        final_story_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "final_story.json")
        with open(final_story_path, "w", encoding="utf-8") as f:
            json.dump({"story": improved}, f, indent=4)

        timing_report = "\n".join([f"{k}: {v:.2f}s" for k, v in timings.items()])
        return background, personas, outline, draft, improved, final_story_path, timing_report, ""

    except Exception as e:
        errors.append(str(e))
        return "", "", "", "", "", "", "", "\n".join(errors) 