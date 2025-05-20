```markdown

##  TODO List

| #   | Task                                                                                   | Assing   | Status / Notes                                |
|-----|----------------------------------------------------------------------------------------|---------|-----------------------------------------------|
| 1   | Test the params passed to LLM and record behavior                                      | Adi     | Inference left only                           |
| 2   | Create test cases for workspace                                                        | Rizvi   | Almost done, few integration tests remain     |
| 3   | Add workflow diagram in README                                                         | Adi     | ✅ Gemacht                                     |
| 4   | Improve logging                                                                         | Rizvi   | In process                                    |
| 5   | Feedback and metric addition                                                           | Adi     | ✅ Gemacht (not integrated with workflow)      |
| 5.1 | Add feedback tools under `agentic_story/tools/`                                        | Rizvi   | Yet to consider                               |
| 5.2 | Add TACCO and SEANCE (different Python versions)                                       | Adi     | Planned                                       |
| 6   | Use `prompts_story.json` to generate stories for analysis                              | Adi     | ✅ Gemacht                                     |
| 7   | Add simple GUI using Gradio for mock presentation                                      | Adi     | ✅ Gemacht                                     |
| 8   | Add framework for prompts, include P2 (see Google Sheets)                              | Adi     | Planned                                       |
| 9   | Add benchmarking framework                                                             | Adi     | Planned                                       |
| 10  | Image generation via multimodal models (e.g. flux)                                     | Rizvi   | In review / Can it be improved?               |
| 2.1 | Add how to run test cases in readme                                                    | Rizvi   |                                      |

### Observations
1. giving precise feedback works
2. even though context widnow of llm (webis) is big, but for better quality it 
shoudl be under some limit (i dont know how to find this limit), 
so some form keyword or summarise agent in loop/in b/w agents , may work
3. integration test case running take alomost 45-60 mins.


# Agentic Story Pipeline

A modular, agent-based pipeline for interactive story generation with human–LLM collaboration. This project orchestrates multiple “agents” (Outline, Background, Persona, Plot, Feedback, Revision, Synthesis, Verification), each backed by a shared LLM client, to produce and refine narrative drafts.

---

##  Features

- **Modular Agents**  
  - Outline → Background → Persona → Plot → Feedback → Revision → Synthesis → Verification  
  - Each agent in its own package, with separate prompt templates (YAML).

- **Human-in-the-Loop**  
  - Inspect & edit after every LLM step via `prompt_edit()`.
  - Collect both LLM and human feedback before revision.

- **Configurable Generation**  
  - Centralized settings in `configs/api_config.yml` (model, endpoint, timeouts, sampling).
  - `.env` support via `python-dotenv`.

- **Streaming & Batch Modes** (in progress-rizvi)  
  - Support for streaming or blocking LLM responses.
  - Automatic handling of JSON and NDJSON formats.

- **Testing & CI**  
  - Unit tests for every agent and client in `tests/`.
  - Example GitHub Actions workflow for automated linting & `pytest`.

---

##  Folder Structure

```

agentic\_story/
├── configs/           # YAML configs (api, logging, generation defaults)
├── prompts/           # LLM “system” & “user” templates (one YAML per agent)
├── modules/
│   ├── clients/       # LLMClient implementation
│   ├── agents/        # Agents: outline, plot, feedback, revision, …
│   ├── pipeline/      # `run_pipeline.py` orchestrator
│   └── utils/         # Shared helpers (I/O, logging, parsing)
├── scripts/           # Convenience scripts (start\_local.sh, deploy.sh)
├── data/              # Examples & output
├── tests/             # Unit & integration tests
├── .env               # Local environment variables (not checked in)
├── requirements.txt   # Python dependencies
└── README.md          # This file

````

---

##  Installation

1. **Clone the repo**  
   ```bash
   git clone https://git.webis.de/code-teaching/projects/project-illumulus-ss25.git
   cd project-illumulus-ss25/only_agents
  
````

2. **Create & activate a virtual environment**

   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

3. **Install dependencies**

   ```bash
   pip install --upgrade pip
   pip install -r requirements.txt
   ```

---
Image
!(/home/prims/Projeckts/rearranging_illumulus_2025_repo/project-illumulus-ss25/only_agents/images_videos/Untitled Diagram(3)-Page-7.drawio.png)


---

##  Configuration (TODO)

1. **Copy `.env.example` to `.env`** (create if missing):

   ```dotenv
   # .env
   LLM_API_URL=https://llm.srv.webis.de/api/chat
   LLM_MODEL=default
   API_CONFIG_PATH=agentic_story/configs/api_config.yml
   ```

2. **Edit `configs/api_config.yml`** to tweak:

   * `llm_api.url` / `model` / `timeout` / `stream`
   * `generation.max_tokens` / `temperature` / `top_p` / `frequency_penalty` / `presence_penalty`

3. **(Optional) Logging** (TODO)

   * Configure `configs/logging.yml` to adjust log levels, handlers, and formatters.

---

## ▶ Usage

Run the full interactive pipeline:

```bash (TODO)
# via start_local.sh (exports env & starts pipeline)
./scripts/start_local.sh

# or manually for terminal interaction:
python3 modules/pipeline/run_pipeline.py

# for GUI interaction
python3 modules/pipeline/gradio_pipeline.py



```

1. Enter your story idea.
2. Review & optionally edit each LLM-generated step: outline, draft, feedback.
3. Provide free-form human feedback.
4. Receive the final revised story.

---

##  Testing & CI  (TODO)

* **Run tests locally**

  ```bash
  pytest --maxfail=1 --disable-warnings -q
  ```

* **GitHub Actions**
  A workflow at `.github/workflows/ci.yml` installs dependencies and runs your test suite on every push & PR to `main`.




```
