#!/usr/bin/env python3
import os
import sys
import tempfile
import subprocess
import json
import csv
import spacy
import wikipediaapi
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Set up project root
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), os.pardir, os.pardir))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

# Logging setup
from modules.utils.log_config import setup_logging, get_logger
setup_logging()
logger = get_logger(__name__)

# Import agents
from modules.clients.llm_client import LLMClient
from modules.agents.background.background_agent import BackgroundAgent
from modules.agents.persona.persona_agent import PersonaAgent
from modules.agents.outline.outline_agent import OutlineAgent
from modules.agents.narrative.narrative_agent import NarrativeAgent
from modules.agents.reflexion.reflexion_agent import ReflexionAgent
from modules.agents.verification.verification_agent import VerificationAgent

# Load spaCy model
# OLD
nlp = spacy.load("en_core_web_sm")

# NEW
#nlp = spacy.load("en_core_web_trf")

# Initialize Wikipedia APIs
wiki_en = wikipediaapi.Wikipedia(user_agent='RagAgent', language='en')
wiki_de = wikipediaapi.Wikipedia(user_agent='RagAgent', language='de')

# Cache file path
CACHE_FILE = os.path.join(project_root, "modules", "cache", "wiki_cache.json")

# Load or initialize cache
if os.path.exists(CACHE_FILE):
    with open(CACHE_FILE, "r", encoding="utf-8") as f:
        wiki_cache = json.load(f)
else:
    wiki_cache = {}

def save_cache():
    with open(CACHE_FILE, "w", encoding="utf-8") as f:
        json.dump(wiki_cache, f, indent=4, ensure_ascii=False)

def fetch_wikipedia_summary(title, label=None, agent_type=None):
    if title in wiki_cache:
        # Update agent_type if not present
        if "agent_type" not in wiki_cache[title] and agent_type:
            wiki_cache[title]["agent_type"] = agent_type
            save_cache()
        return wiki_cache[title]["summary"]

    # Try English first
    page_en = wiki_en.page(title)
    summary = ""
    if page_en.exists() and page_en.summary.strip():
        summary = page_en.summary[:1000]
        print(f"[Wikipedia] Found in English: {title}")
    else:
        # Fallback to German
        page_de = wiki_de.page(title)
        if page_de.exists() and page_de.summary.strip():
            summary = page_de.summary[:1000]
            print(f"[Wikipedia] Found in German: {title}")

    wiki_cache[title] = {"summary": summary, "label": label, "agent_type": agent_type}
    save_cache()
    return summary

def get_entity_context_for_agent(agent_type):
    return "\n".join(
        data["summary"]
        for title, data in wiki_cache.items()
        if isinstance(data, dict) and data.get("agent_type") == agent_type
    )

def extract_entities(text):
    doc = nlp(text)
    entities = {
        "BackgroundAgent": [],
        "PersonaAgent": [],
        "OutlineAgent": []
    }
    for ent in doc.ents:
        label = ent.label_
        value = ent.text
        if label in ["GPE", "DATE", "LOC", "FAC", "ORG"]:
            entities["BackgroundAgent"].append((value, label))
        elif label in ["PERSON", "AGE"]:
            entities["PersonaAgent"].append((value, label))
        elif label in ["EVENT", "WORK_OF_ART"]:
            entities["OutlineAgent"].append((value, label))
    return entities

def prompt_edit(header: str, current: str) -> str:
    """
    Show the LLM output, then let the user either:
      • Press ENTER to keep it as-is
      • Type 'e' (and ENTER) to open it in $EDITOR for full multi-line editing
      • Or paste a one-line replacement directly
    """
    print(f"\n{'─'*60}\n{header}\n")
    print(current)
    print(f"\n{'─'*60}")
    choice = input("✏️  Press ENTER to accept, type 'e' to edit in editor, or paste replacement: ").strip()

    # 1) Inline replacement
    if choice and choice.lower() != 'e':
        return choice

    # 2) Open $EDITOR for full edit
    if choice.lower() == 'e':
        editor = os.getenv('EDITOR', 'vi')
        with tempfile.NamedTemporaryFile(suffix=".md", delete=False, mode='w+', encoding='utf-8') as tf:
            tf.write(current)
            tf.flush()
            subprocess.call([editor, tf.name])
            tf.seek(0)
            edited = tf.read()
        try:
            os.unlink(tf.name)
        except OSError:
            pass
        return edited

    # 3) Default (ENTER): keep as-is
    return current

def main():
    # ———————————————————————
    # Sanity check
    # ———————————————————————
    if not os.getenv("LLM_API_URL"):
        print("Error: Please set LLM_API_URL in your .env")
        sys.exit(1)

    # ———————————————————————
    # Initialize
    # ———————————————————————
    client = LLMClient()
    background_agent   = BackgroundAgent(client)
    persona_agent      = PersonaAgent(client)
    outline_agent      = OutlineAgent(client)
    narrative_agent    = NarrativeAgent(client)
    reflexion_agent    = ReflexionAgent(client)
    verification_agent = VerificationAgent(client)

    idea = input("  Enter your story idea: ").strip()

    # Extract entities
    entities = extract_entities(idea)

    # Cache entities with their label and agent type
    for agent_type, ent_list in entities.items():
        for ent, label in ent_list:
            fetch_wikipedia_summary(ent, label=label, agent_type=agent_type)

    background_context = get_entity_context_for_agent("BackgroundAgent")
    persona_context    = get_entity_context_for_agent("PersonaAgent")
    outline_context    = get_entity_context_for_agent("OutlineAgent")

    # 1) Background
    print("\n[1] Generating Background…")
    background = background_agent.generate_background(idea + "\n\n" + background_context)
    background = prompt_edit(" Background (setting, mood, context):", background)

    # 2) Personas
    print("\n[2] Generating Personas…")
    personas = persona_agent.generate_personas(idea + "\n\n" + persona_context)
    personas = prompt_edit(" Personas (characters, arcs, conflicts):", personas)

    # 3) Outline
    print("\n[3] Generating Outline…")
    outline = outline_agent.generate_outline(idea + "\n\n" + outline_context)
    outline = prompt_edit(" Outline (3-act structure & key beats):", outline)

    # 4) Narrative
    print("\n[4] Synthesizing & Expanding Narrative…")
    draft = narrative_agent.generate(background, personas, outline)
    draft = prompt_edit(" First Draft (integrated + full narrative):", draft)

    # 5) REFLEXION PROCESS

    # Ask human for feedback directly here:
    print("\n[5] Enter your own feedback (type ‘END’ on its own line to finish):")
    human_lines = []
    while True:
        line = input()
        if line.strip().upper() == "END":
            break
        human_lines.append(line)
    human_feedback = "\n".join(human_lines)

    # Use ReflexionAgent to combine draft + LLM feedback + human feedback, and improve iteratively
    improved = reflexion_agent.improve_story(draft, human_feedback=human_feedback)
    improved = prompt_edit("🔁 Reflexion-Refined Story (optional adjustments):", improved)

    # 6) Verification
    print("\n[6] Verifying Revised Story…")
    report = verification_agent.verify(improved)
    report = prompt_edit(" Verification Report (accept or adjust):", report)

    # Final Output
    print("\n === Final Story ===\n")
    print(report)

    # Save the final story as JSON
    with open("final_story.json", "w", encoding="utf-8") as f:
        json.dump({"story": improved}, f, indent=4)
    print("\n Final story saved to final_story.json")

    # Save story to CSV
    csv_file = "generated_stories.csv"
    fieldnames = ["Story Number", "Story"]

    try:
        if not os.path.isfile(csv_file):
            next_story_num = 1
            with open(csv_file, mode='w', newline='', encoding='utf-8') as f:
                writer = csv.DictWriter(f, fieldnames=fieldnames, quoting=csv.QUOTE_ALL)
                writer.writeheader()
        else:
            with open(csv_file, mode='r', newline='', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                existing_rows = list(reader)
                next_story_num = len(existing_rows) + 1

        with open(csv_file, mode='a', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames, quoting=csv.QUOTE_ALL)
            writer.writerow({
                "Story Number": f"Story {next_story_num}",
                "Story": improved
            })
        print(f" ✅ Story {next_story_num} saved to {csv_file}")

    except Exception as e:
        print(f"❌ Error saving story to CSV: {e}")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n[!] Interrupted by user. Exiting.")
