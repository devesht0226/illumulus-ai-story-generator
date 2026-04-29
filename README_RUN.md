# Running Project Illumulus

This document describes the verified local run flow on Windows.

## Recommended start (Windows)

From repo root:

```powershell
cd "E:\FINAL PROJECT\project-illumulus-ss25"
```

Use the batch launcher:

```powershell
.\run_project.bat
```

## Manual start (most reliable)

Open two terminals.

### Terminal 1 — DeepFace API

```powershell
cd "E:\FINAL PROJECT\project-illumulus-ss25\frontend\deepface-service"
& "E:\FINAL PROJECT\.venv\Scripts\python.exe" deepface_api_server.py
```

### Terminal 2 — Streamlit UI

```powershell
cd "E:\FINAL PROJECT\project-illumulus-ss25\frontend\ai_story_ui"
& "E:\FINAL PROJECT\.venv\Scripts\python.exe" -m streamlit run app.py
```

## URLs

- DeepFace API: [http://localhost:8000](http://localhost:8000)
- Streamlit UI: [http://localhost:8501](http://localhost:8501)

## Install dependencies

```powershell
cd "E:\FINAL PROJECT\project-illumulus-ss25\frontend\deepface-service"
& "E:\FINAL PROJECT\.venv\Scripts\python.exe" -m pip install -r requirements.txt

cd "E:\FINAL PROJECT\project-illumulus-ss25\frontend\ai_story_ui"
& "E:\FINAL PROJECT\.venv\Scripts\python.exe" -m pip install -r requirements.txt

cd "E:\FINAL PROJECT\project-illumulus-ss25\only_agents"
& "E:\FINAL PROJECT\.venv\Scripts\python.exe" -m pip install -r requirements.txt
```

## Verify setup

```powershell
cd "E:\FINAL PROJECT\project-illumulus-ss25\frontend"
& "E:\FINAL PROJECT\.venv\Scripts\python.exe" test_setup.py
```

## Runtime outputs

- Stories and scene images: `only_agents/generated_stories/<uuid>/`
- Feedback CSV: `frontend/ai_story_ui/feedback.csv`
- Exported PDF: `frontend/ai_story_ui/components/storybook.pdf`

**Repository examples (for sharing / grading):** see the `examples/` folder — sample `story.json` + images, `feedback.example.csv`, and `storybook.example.pdf`. These are not live run outputs; they show the same file shapes for anyone browsing GitHub.

## Stop services

- Press `Ctrl+C` in both terminals.

