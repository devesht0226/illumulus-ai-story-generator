import os
import json
import asyncio
import sys
import time
import logging
import re
from dataclasses import dataclass, asdict
from dotenv import load_dotenv
from datetime import datetime
from loguru import logger

# --- Setup & Configuration ---

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

load_dotenv()

# Define a clear project root to resolve all paths absolutely
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), os.pardir, os.pardir))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)
print(f"PROJECT ROOT in streamline {PROJECT_ROOT}")
# Import modules using the updated sys.path
from modules.clients.llm_client import LLMClient
from modules.agents.background.background_agent import BackgroundAgent
from modules.agents.persona.persona_agent import PersonaAgent
from modules.agents.outline.outline_agent import OutlineAgent
from modules.agents.narrative.narrative_agent import NarrativeAgent
from modules.agents.reflexion.reflexion_agent import ReflexionAgent
from modules.clients.image_client import WebisImageClient
from pathlib import Path
from modules.utils.json_utils import robust_json_loads



# --- Data Structures for Clarity ---

@dataclass
class StoryContext:
    """Encapsulates all input parameters for the story generation."""
    uuid: str
    idea: str
    genre: str
    tone: str
    audience: str
    uploaded_background: str | None = None
    uploaded_personas: str | None = None
    human_feedback_text: str | None = ""
    max_tokens: int = 100
    temperature: float = 0.7
    top_p: float = 1.0
    freq_penalty: float = 0.0
    pres_penalty: float = 0.0

@dataclass
class StoryResult:
    """Encapsulates the results and metadata of the generation process."""
    background: str = ""
    personas: str = ""
    outline: str = ""
    draft: str = ""
    improved_story: str = ""
    final_story_path: str = ""
    timing_report: str = ""
    error: str = ""

# --- Agent Initialization ---

# Initialize clients and agents once, using absolute paths
try:
    CONFIG_PATH = os.path.join(PROJECT_ROOT, "configs", "api_config.yml")
    client = LLMClient(config_path=CONFIG_PATH)
    background_agent = BackgroundAgent(client)
    persona_agent = PersonaAgent(client)
    outline_agent = OutlineAgent(client)
    narrative_agent = NarrativeAgent(client)
    reflexion_agent = ReflexionAgent(client)
    logging.info("✅ Agents initialized successfully.")
except Exception as e:
    logging.critical(f"🔥 Failed to initialize agents. Error: {e}")
    # Exit or handle critical failure appropriately
    sys.exit(1)

# --- Core Pipeline Logic ---

async def run_stepwise_story_pipeline(ctx: StoryContext, progress_callback=None) -> StoryResult:
    """
    Runs the end-to-end story generation pipeline asynchronously.
    Args:
        ctx: A StoryContext object containing all necessary inputs.
        progress_callback: Optional function to call with progress messages and intermediate results.
    Returns:
        A StoryResult object containing the generated artifacts and metadata.
    """
    def call_progress(msg, **kwargs):
        if progress_callback:
            try:
                progress_callback(msg, **kwargs)
            except TypeError:
                # fallback for old callback signature
                progress_callback(msg)

    call_progress("▶️ Starting story pipeline...")
    logging.info(f"▶️ Starting story pipeline for UUID={ctx.uuid}")
    logging.debug(f"Context: {asdict(ctx)}")
    
    context_prefix = (
        f"Genre: {ctx.genre}\nTone: {ctx.tone}\nAudience: {ctx.audience}\n"
        f"Idea: {ctx.idea}\n\n"
        f"Generation Settings:\n"
        f"max_tokens={ctx.max_tokens}, temperature={ctx.temperature}, top_p={ctx.top_p}, "
        f"frequency_penalty={ctx.freq_penalty}, presence_penalty={ctx.pres_penalty}"
    )
    timings: dict[str, float] = {}
    result = StoryResult()

    try:
        # Step 1: Generate Outline, Background, and Personas concurrently
        t0 = time.time()
        call_progress("🔄 Generating Outline, Background & Personas...")
        logging.info("🔄 Launching Outline, Background & Personas generation tasks")
        outline_task = asyncio.to_thread(outline_agent.generate_outline, context_prefix)
        if ctx.uploaded_background:
            logging.info("📁 Using uploaded background")
            background_task = asyncio.sleep(0, result=ctx.uploaded_background)
        else:
            background_task = asyncio.to_thread(background_agent.generate_background, context_prefix)

        if ctx.uploaded_personas:
            logging.info("📁 Using uploaded personas")
            personas_task = asyncio.sleep(0, result=ctx.uploaded_personas)
        else:
            personas_task = asyncio.to_thread(persona_agent.generate_personas, context_prefix)

        result.outline, result.background, result.personas = await asyncio.gather(
            outline_task, background_task, personas_task
        )
        timings["Outline/Background/Personas"] = time.time() - t0
        call_progress(
            f"✅ Outline, Background & Personas generated in {timings['Outline/Background/Personas']:.2f}s",
            outline=result.outline, background=result.background, personas=result.personas
        )
        logging.info(f"✅ Completed Step 1 in {timings['Outline/Background/Personas']:.2f}s")
        logging.debug(f"Outline (first 200 chars): {result.outline[:200]!r}")
        logging.debug(f"Background (first 200 chars): {result.background[:200]!r}")
        logging.debug(f"Personas (first 200 chars): {result.personas[:200]!r}")
        
        print(f'I am here {ctx.uuid}')
        # Step 2: Generate the initial draft
        t1 = time.time()
        call_progress("📝 Generating initial draft...")
        logging.info("📝 Generating initial draft")
        result.draft = await asyncio.to_thread(
            narrative_agent.generate,
            result.background,
            result.personas,
            result.outline,
            ctx.uuid
        )
        timings["Drafting"] = time.time() - t1
        call_progress(
            f"✅ Draft generated in {timings['Drafting']:.2f}s",
            draft=result.draft
        )
        logging.info(f"✅ Completed Step 2 in {timings['Drafting']:.2f}s")
        logging.debug(f"Draft (first 200 chars): {result.draft[:200]!r}")

        # Step 3: Improve the story with reflexion
        t2 = time.time()
        call_progress("🛠️  Improving story via ReflexionAgent...")
        logging.info("🛠️  Improving story via ReflexionAgent")
        result.improved_story = await asyncio.to_thread(
            reflexion_agent.improve_story,
            result.draft,
            ctx.uuid,
            # human_feedback=ctx.human_feedback_text,
        )
        timings["Reflexion"] = time.time() - t2
        call_progress(
            f"✅ Story improved via ReflexionAgent in {timings['Reflexion']:.2f}s",
            improved_story=result.improved_story
        )
        logging.info(f"✅ Completed Step 3 in {timings['Reflexion']:.2f}s")
        logging.debug(f"Improved Story (first 200 chars): {result.improved_story[:200]!r}")

        try:
            # After reflexion pass, `result.improved_story` is now a JSON string
            call_progress("🔄 Parsing improved story JSON and generating images...")
            logging.info("🔄 Parsing improved_story JSON")
            data = robust_json_loads(result.improved_story)
            scenes = data.get("scenes", [])

            # Step 5: Generate & save images for each scene
            logging.info("🎨 Generating images for each scene")
            output_dir = Path(PROJECT_ROOT) / "generated_stories" / ctx.uuid
            output_dir.mkdir(parents=True, exist_ok=True)
            img_client = WebisImageClient()
            images_dir = output_dir
            images_dir.mkdir(parents=True, exist_ok=True)
            for scene in scenes:
                # image path relative
                img_rel = scene.get("image")
                if not img_rel:
                    prompt = f"{scene['title']}: {scene['paragraphs'][0][:100]}..."
                    img = img_client.generate_image(prompt, num_images=1)
                    img_path = images_dir / f"scene{scene['id']}.png"
                    img.save(img_path, format="PNG")
                    scene["image"] = str(img_path.relative_to(PROJECT_ROOT))

            # Step 6: Write final JSON
            call_progress("💾 Writing final story JSON...")
            logging.info("💾 Writing final JSON payload")
            payload = {"user_id": ctx.uuid, "scenes": scenes}
            if "story_title" in data and data["story_title"]:
                payload["story_title"] = data["story_title"]
            output_path = output_dir / "story.json"

            print(f'output json : {output_path}')
            output_path.parent.mkdir(exist_ok=True)
            with open(output_path, "w", encoding="utf-8") as f:
                json.dump(payload, f, indent=2)
            result.final_story_path = str(output_path)

            call_progress("✅ Pipeline complete!")
            logging.info("✅ Pipeline complete")
        except Exception as e:
            error_message = f"Pipeline error: Failed to parse the story JSON from the LLM response. Error: {e}"
            logger.error(f"🔥 {error_message} for {ctx.uuid}")
            logger.debug(f"Problematic text from LLM:\n---\n{result.improved_story}\n---")
            return StoryResult(uuid=ctx.uuid, error=error_message)
    except Exception as e:
        logging.error(f"🔥 Unexpected error in pipeline for {ctx.uuid}: {e}", exc_info=True)
        result.error = str(e)

    return result

