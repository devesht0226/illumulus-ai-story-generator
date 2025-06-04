import gradio as gr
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

# Import modules
from modules.clients.llm_client import LLMClient
from modules.agents.background.background_agent import BackgroundAgent
from modules.agents.persona.persona_agent import PersonaAgent
from modules.agents.outline.outline_agent import OutlineAgent
from modules.agents.narrative.narrative_agent import NarrativeAgent
from modules.agents.reflexion.reflexion_agent import ReflexionAgent
from modules.agents.verification.verification_agent import VerificationAgent

# Initialize agents
client = LLMClient()
background_agent = BackgroundAgent(client)
persona_agent = PersonaAgent(client)
outline_agent = OutlineAgent(client)
narrative_agent = NarrativeAgent(client)
reflexion_agent = ReflexionAgent(client)
verification_agent = VerificationAgent(client)

# Main pipeline function
async def run_stepwise_story_pipeline(idea, genre, tone, audience, uploaded_background, uploaded_personas,
                                       human_feedback_text, max_tokens, temperature, top_p, freq_penalty, pres_penalty):
    context_prefix = (
        f"Genre: {genre}\nTone: {tone}\nAudience: {audience}\nIdea: {idea}\n\n"
        f"Generation Settings:\n"
        f"max_tokens={max_tokens}, temperature={temperature}, top_p={top_p}, "
        f"frequency_penalty={freq_penalty}, presence_penalty={pres_penalty}"
    )
    timings = {}
    errors = []

    try:
        t0 = time.time()
        background_task = asyncio.create_task(asyncio.to_thread(background_agent.generate_background, context_prefix))
        personas_task = asyncio.create_task(asyncio.to_thread(persona_agent.generate_personas, context_prefix))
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

        t4 = time.time()
        verification = await asyncio.to_thread(verification_agent.verify, improved)
        timings["Verification"] = time.time() - t4

        with open("final_story.json", "w", encoding="utf-8") as f:
            json.dump({"story": improved}, f, indent=4)

        timing_report = "\n".join([f"{k}: {v:.2f}s" for k, v in timings.items()])
        return background, personas, outline, draft, improved, verification, "final_story.json", timing_report, ""

    except Exception as e:
        errors.append(str(e))
        return "", "", "", "", "", "", "", "", "\n".join(errors)

# Gradio UI
with gr.Blocks(title="Reflexion-Based Story Generator") as demo:
    gr.Markdown("# ✨ Reflexion-Based Story Generator")

    with gr.Row():
        idea = gr.Textbox(label="Story Idea", placeholder="e.g., A robot discovers emotions", lines=2)
        genre = gr.Dropdown(["Fantasy", "Sci-Fi", "Mystery", "Romance", "Horror"], label="Genre")
        tone = gr.Dropdown(["Serious", "Comedic", "Dark", "Lighthearted"], label="Tone")
        audience = gr.Dropdown(["Adult", "Teen", "Kids"], label="Target Audience")

    with gr.Accordion("Optional: Upload Custom Background & Personas", open=False):
        uploaded_background = gr.Textbox(label="Custom Background", lines=6, placeholder="Paste background text...")
        uploaded_personas = gr.Textbox(label="Custom Personas", lines=6, placeholder="Paste character profiles...")

    with gr.Accordion("Generation Settings", open=False):
        max_tokens = gr.Slider(100, 1000, value=350, step=50, label="Max Tokens")
        temperature = gr.Slider(0.0, 1.0, value=0.7, step=0.05, label="Temperature")
        top_p = gr.Slider(0.1, 1.0, value=0.9, step=0.05, label="Top-p")
        freq_penalty = gr.Slider(0.0, 2.0, value=0.0, step=0.1, label="Frequency Penalty")
        pres_penalty = gr.Slider(0.0, 2.0, value=0.0, step=0.1, label="Presence Penalty")

    human_feedback_text = gr.Textbox(label="Your Feedback (Optional)", placeholder="Write suggestions to improve the story...", lines=4)

    run_button = gr.Button("🚀 Generate Story")

    with gr.Tabs():
        with gr.Tab("Background"):
            out_background = gr.Textbox(label="Generated Background", lines=8)
        with gr.Tab("Personas"):
            out_personas = gr.Textbox(label="Generated Personas", lines=8)
        with gr.Tab("Outline"):
            out_outline = gr.Textbox(label="Story Outline", lines=8)
        with gr.Tab("First Draft"):
            out_draft = gr.Textbox(label="First Draft", lines=12)
        with gr.Tab("Final Story"):
            out_revised = gr.Textbox(label="Final Story (Improved)", lines=12)
        with gr.Tab("Verification Report"):
            out_verification = gr.Textbox(label="Verification Report", lines=8)

    story_file = gr.File(label="📄 Download Final Story")
    timing_report = gr.Textbox(label="⏱️ Timing Breakdown", lines=6)
    error_output = gr.Textbox(label="❗ Errors", lines=4)

    run_button.click(
        fn=run_stepwise_story_pipeline,
        inputs=[
            idea, genre, tone, audience,
            uploaded_background, uploaded_personas,
            human_feedback_text,
            max_tokens, temperature, top_p, freq_penalty, pres_penalty
        ],
        outputs=[
            out_background, out_personas, out_outline,
            out_draft, out_revised, out_verification,
            story_file, timing_report, error_output
        ]
    )

if __name__ == "__main__":
    demo.launch(share=True)
