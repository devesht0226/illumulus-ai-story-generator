## TODO
1. stories generated through agentic workflow, follows similar narration style 
  1.1. Lack of Knowledge of different style of short story generation
  1.2 Word analysis based on the generated stories, help to conclude the narration quality (learn from kaggle notebook and implement)
# Project Illumulus SS25

**Project Illumulus SS25** is an experimental R&D framework focused on **agent-based reasoning**, **reflection**, and **thought-chaining** in AI systems. The goal is to build modular, interpretable pipelines that combine prompting strategies like **Chain-of-Thought (CoT)**, **ReAct**, and **Reflexion**, with agent orchestration and human-in-the-loop interaction.

---

##  Directory Overview & Module Status

| Module          | Type      | Status         | Owner | Purpose                                                                 |
|------------------|-----------|----------------|--------|-------------------------------------------------------------------------|
| `api/`           | Internal  | 🚧 In Progress  | –      | Backend API for running agents, managing prompt dispatch, and handling LLM calls |
| `Archive/`       | Internal  | Extra   | –      | Legacy experiments, early prototypes, and archived implementations      |
| `frontend/`      | Internal  | 🚧 In Progress  | –      | Web-based UI/UX for agent interaction, prompt editing, and story visualization |
| `imgs/`          | Internal  | 📁 Ready        | –      | Visual documentation, including workflow diagrams and architectural sketches |
| `only_agents/`   | Core Repo | ✅ Active       | –      | **Central modular agent pipeline** supporting multiple prompting strategies: **Chain-of-Thought (CoT), ReAct, Reflexion, Chain-of-Thought Sampling, ReAct-CoT hybrid** |

---

##  `only_agents/`: Unified Prompting + Agents Hub (TODO)

`only_agents/` serves as the **core experimental engine** of the project, designed to test and evaluate different prompting paradigms in a modular, agentic architecture.

###  Core Features

 **Modular agent pipeline** with dedicated components for:
  - `OutlineAgent`
  - `BackgroundAgent`
  - `PersonaAgent`
  - `PlotAgent`
  - `SynthesisAgent`
  - `FeedbackAgent`
  - `RevisionAgent`
  - `ReflexionAgent`
  - `VerificationAgent`

  **Pluggable prompting strategies**, including:
  - **Chain-of-Thought (CoT)** — step-by-step reasoning prompts
  - **ReAct** — interleaved reasoning and action sequences
  - **Reflexion** — self-evaluation and improvement over iterations
  - **Chain-of-Thought Sampling** — multi-path CoT with ensemble voting
  - **ReAct-CoT Hybrid** — combined tool-use with stepwise reasoning

  **Human-in-the-loop** editing:
  - Prompt review and manual override after each step
  - Optional editing via command line or `$EDITOR`

  **Benchmarking-ready**:
  - Hooks for evaluation metrics (e.g., BLEU, Self-BLEU, GEval, Perplexity)
  - Feedback logging for both LLM and human input

  **Configurable prompting layer**:
  - YAML-based prompt templates per agent
  - Strategy pattern for injecting prompting logic

  **Multimodal extensions **:
  - Support for image generation agents via external tools (e.g., stable diffusion, flux)

---

> Agents are designed to be independently runnable, but can also be orchestrated as a full pipeline.  
> Prompting behavior is abstracted through `PromptingStrategy` classes, allowing easy swapping and experimentation across methods.

---

##  Why This Matters

This setup allows us to:
- Experiment with prompting paradigms **without rewriting agents**
- Run large-scale comparative studies on story quality, coherence, creativity
- Integrate evaluation metrics (e.g. perplexity, BLEU, self-BLEU, GEval)
- Enable **reflection-driven** revisions and verifications

---

## 🧩 Visual Aids (TODO)

All workflow diagrams and component maps are stored in `imgs/`.

---

## 🏁 Getting Started (TODO)

)

Refer to `only_agents/README.md` for:
- Agent architecture
- Prompt injection system
- Example interaction runs
- TODOs and contribution notes

---

## ✨ Acknowledgements

This work is inspired by ongoing advancements in **interpretable LLM behavior**, **prompting frameworks**, and **agent-centric reasoning pipelines**.

---
