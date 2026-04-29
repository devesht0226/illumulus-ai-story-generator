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
from pathlib import Path

# --- Setup & Configuration ---
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
load_dotenv()

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), os.pardir, os.pardir))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)
print(f"PROJECT ROOT in streamline {PROJECT_ROOT}")

# --- Module Imports ---
from modules.clients.llm_client import LLMClient
from modules.agents.background.background_agent import BackgroundAgent
from modules.agents.persona.persona_agent import PersonaAgent
from modules.agents.outline.outline_agent import OutlineAgent
from modules.agents.narrative.narrative_agent import NarrativeAgent
from modules.agents.reflexion.reflexion_agent import ReflexionAgent
from modules.clients.image_client import WebisImageClient
from modules.utils.json_utils import robust_json_loads

# --- Data Structures for Clarity ---


def _build_fallback_story_data(ctx: "StoryContext", source_text: str) -> dict:
    """
    Build a minimal valid story JSON when model output is not parseable JSON.
    """
    clean = (source_text or "").strip()
    if not clean:
        clean = f"A {ctx.genre} story about {ctx.idea}."

    paragraphs = [p.strip() for p in re.split(r"\n\s*\n+", clean) if p.strip()]
    if not paragraphs:
        paragraphs = [clean]

    while len(paragraphs) < 9:
        paragraphs.append(paragraphs[-1])
    paragraphs = paragraphs[:9]

    scenes = []
    for idx in range(3):
        start = idx * 3
        scenes.append(
            {
                "id": idx + 1,
                "title": f"Scene {idx + 1}",
                "image": None,
                "paragraphs": paragraphs[start:start + 3],
                "metadata": {},
            }
        )

    return {
        "user_id": ctx.uuid,
        "story_title": f"{ctx.genre} Journey",
        "scenes": scenes,
    }

@dataclass
class StoryContext:
    uuid: str
    idea: str
    genre: str
    tone: str
    audience: str
    character_name: str = ""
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
    background: str = ""
    personas: str = ""
    outline: str = ""
    draft: str = ""
    improved_story: str = ""
    final_story_path: str = ""
    timing_report: str = ""
    error: str = ""

# --- Agent Initialization ---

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
    sys.exit(1)

# --- Core Pipeline Logic ---

async def run_stepwise_story_pipeline(ctx: StoryContext, progress_callback=None) -> StoryResult:
    def _coerce_non_empty(value: str, fallback: str) -> str:
        text = (value or "").strip()
        return text if text else fallback

    def call_progress(msg, **kwargs):
        if progress_callback:
            try:
                progress_callback(msg, **kwargs)
            except TypeError:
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
            # Character preferences and fallback injection
            character_prefs = []
            fallback_character_name = ctx.character_name or "Unknown"
            fallback_character_age = ctx.audience or "Unknown"

            if fallback_character_name:
                character_prefs.append(f"Main character name: {fallback_character_name}")
            if fallback_character_age:
                character_prefs.append(f"Main character age: {fallback_character_age}")
            character_prefs.append(f"Main character emotion: {ctx.tone}")

            # Inject fallback values into PersonaAgent
            persona_agent.fallback_character_name = fallback_character_name
            persona_agent.fallback_character_age = fallback_character_age

            personas_task = asyncio.to_thread(persona_agent.generate_personas, context_prefix, character_prefs)

        result.outline, result.background, result.personas = await asyncio.gather(
            outline_task, background_task, personas_task
        )
        result.outline = _coerce_non_empty(
            result.outline,
            f"Act I: Introduce {ctx.idea}. Act II: A complication emerges. Act III: Resolution with growth.",
        )
        result.background = _coerce_non_empty(
            result.background,
            f"Setting: A {ctx.tone.lower()} {ctx.genre.lower()} world centered around {ctx.idea}.",
        )
        result.personas = _coerce_non_empty(
            result.personas,
            f"Name: {ctx.character_name or 'Protagonist'}\nAge: {ctx.audience}\nRole: Protagonist",
        )
        timings["Outline/Background/Personas"] = time.time() - t0
        call_progress(
            f"✅ Outline, Background & Personas generated in {timings['Outline/Background/Personas']:.2f}s",
            outline=result.outline, background=result.background, personas=result.personas
        )
        logging.info(f"✅ Completed Step 1 in {timings['Outline/Background/Personas']:.2f}s")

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
        result.draft = _coerce_non_empty(
            result.draft,
            json.dumps(_build_fallback_story_data(ctx, f"A {ctx.genre} story about {ctx.idea}."), ensure_ascii=False),
        )
        timings["Drafting"] = time.time() - t1
        call_progress(f"✅ Draft generated in {timings['Drafting']:.2f}s", draft=result.draft)
        logging.info(f"✅ Completed Step 2 in {timings['Drafting']:.2f}s")

        # Step 3: Improve the story with reflexion
        t2 = time.time()
        call_progress("🛠️  Improving story via ReflexionAgent...")
        logging.info("🛠️  Improving story via ReflexionAgent")
        result.improved_story = await asyncio.to_thread(
            reflexion_agent.improve_story,
            result.draft,
            ctx.uuid,
            ctx.human_feedback_text or "",
        )
        result.improved_story = _coerce_non_empty(result.improved_story, result.draft)
        timings["Reflexion"] = time.time() - t2
        call_progress(f"✅ Story improved via ReflexionAgent in {timings['Reflexion']:.2f}s", improved_story=result.improved_story)
        logging.info(f"✅ Completed Step 3 in {timings['Reflexion']:.2f}s")

        # Step 4–6: Parse JSON, generate images, write final story
        call_progress("🔄 Parsing improved story JSON and generating images...")
        logging.info("🔄 Parsing improved_story JSON")
        try:
            data = robust_json_loads(result.improved_story)
        except json.JSONDecodeError:
            logging.warning("⚠️ Reflexion output is not valid JSON; falling back to draft JSON")
            try:
                data = robust_json_loads(result.draft)
            except json.JSONDecodeError:
                logging.warning("⚠️ Draft output is also not valid JSON; constructing fallback story JSON")
                data = _build_fallback_story_data(ctx, result.improved_story or result.draft)
        scenes = data.get("scenes", [])

        output_dir = Path(PROJECT_ROOT) / "generated_stories" / ctx.uuid
        output_dir.mkdir(parents=True, exist_ok=True)
        img_client = WebisImageClient()

        for scene in scenes:
            img_rel = scene.get("image")
            scene.setdefault("metadata", {})
            scene.setdefault("title", f"Scene {scene.get('id', 1)}")
            paragraphs = scene.get("paragraphs")
            if not isinstance(paragraphs, list) or not paragraphs:
                paragraphs = [f"Story continuation for {scene['title']}."]
                scene["paragraphs"] = paragraphs
            # Normalize to 3 paragraphs so UI/PDF layout stays consistent.
            while len(scene["paragraphs"]) < 3:
                scene["paragraphs"].append(scene["paragraphs"][-1])

            existing_img_path = None
            if img_rel:
                existing_img_path = Path(PROJECT_ROOT) / str(img_rel).replace("\\", "/")
            needs_generation = not img_rel or not (existing_img_path and existing_img_path.exists())

            if needs_generation:
                prompt = f"{scene['title']}: {paragraphs[0][:100]}..."
                img = img_client.generate_image(prompt, num_images=1)
                img_path = output_dir / f"scene{scene['id']}.png"
                img.save(img_path, format="PNG")
                scene["image"] = str(img_path.relative_to(PROJECT_ROOT))

        # Write final story JSON
        call_progress("💾 Writing final story JSON...")
        logging.info("💾 Writing final JSON payload")
        payload = {"user_id": ctx.uuid, "scenes": scenes}
        if "story_title" in data and data["story_title"]:
            payload["story_title"] = data["story_title"]
        output_path = output_dir / "story.json"
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(payload, f, indent=2)
        result.final_story_path = str(output_path)

        call_progress("✅ Pipeline complete!")
        logging.info("✅ Pipeline complete")

    except Exception as e:
        logging.error(f"🔥 Unexpected error in pipeline for {ctx.uuid}: {e}", exc_info=True)
        result.error = str(e)

    return result
