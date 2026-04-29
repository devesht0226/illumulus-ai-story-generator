# Illumulus Only Agents

This folder contains the story-generation backend used by the Streamlit frontend.
It includes prompt-driven agents, a reflexion loop, robust JSON parsing, and scene-level image generation.

## What this module does

- Generates `background`, `personas`, and `outline`
- Expands into story scenes (`narrative` phase)
- Improves story with `reflexion`
- Writes final output to `only_agents/generated_stories/<uuid>/story.json`
- Generates and stores scene images (`scene1.png`, `scene2.png`, `scene3.png`)

## Current pipeline entry points

The active pipeline files are:

- `modules/pipeline/streamlit_pipeline_reflexion.py` (used by Streamlit app)
- `modules/pipeline/run_pipeline_reflexion.py` (CLI-style runner)
- `modules/pipeline/gradio_pipeline_reflexion.py` (Gradio variant)
- `modules/pipeline/auto_story_batch.py` (batch mode)

## Setup

From repo root:

```powershell
cd "E:\FINAL PROJECT\project-illumulus-ss25"
```

Create and activate virtual environment (Windows PowerShell):

```powershell
python -m venv .venv
& ".\.venv\Scripts\Activate.ps1"
```

Install backend dependencies:

```powershell
cd only_agents
pip install -r requirements.txt
```

## Configuration

Configure API values in either `.env` or `configs/api_config.yml`.

Example `.env`:

```dotenv
LLM_API_URL=https://llm.srv.webis.de/api/chat
LLM_MODEL=default
```

`configs/api_config.yml` controls defaults like timeout, temperature, top_p, penalties, and stream mode.

## Output structure

Each generation creates:

```text
only_agents/generated_stories/<uuid>/
├── story.json
├── scene1.png
├── scene2.png
└── scene3.png
```

## Local validation

Run a basic setup check from repo root:

```powershell
cd frontend
python test_setup.py
```

Run backend client tests:

```powershell
cd ..\only_agents
pytest -q tests/test_clients.py
```

## Notes for contributors

- Do not commit secrets (`.env`, tokens, credentials).
- Do not commit runtime artifacts from `generated_stories/`.
- Keep prompts and schema aligned so story JSON remains parseable and scene-safe.
