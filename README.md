

# Project Illumulus SS25

**Project Illumulus SS25** is an experimental research and development framework for agent-based reasoning, reflection, and thought-chaining strategies in AI systems. It is work towards  modular implementations of reasoning paradigms such as CoT (Chain-of-Thought), ReAct, and Reflexion, along with API components and frontend tooling for testing and visualization.

##  Directory Overview

## 📋 Module Status Overview

| Module                               | Type     | Status       | Lead/Owner | Notes |
|--------------------------------------|----------|--------------|------------|-------|
| `act/`                               | Internal | In Progress  | –          | Action/agent logic |
| `api/`                               | Internal | In Progress  | –          | API backend for agents |
| `Archive/`                           | Internal | --   | –          | Legacy or old experiments |
| `chain_of_thought/`                 | Repo     | Ideation   | –          | Core CoT reasoning logic |
| `chain_of_thought_sampling/`        | Repo     | Ideation    | –          | Sampling strategies for CoT |
| `chain_of_thought_sampling____ReAct/` | Repo   | Ideation    | –          | Combined ReAct + CoT |
| `frontend/`                          | Internal | In Progress  | –          | UI/UX components |
| `imgs/`                              | Internal | --      | –          | Visuals and diagrams |
| `only_agents/`                       | Repo     | ✅ Running   | –          | Agents without CoT logic |
| `ReAct____chain_of_thought/`        | Repo     | Ideation   | –          | ReAct-CoT integration |
| `reflexion/`                         | Repo     | Ideation  | –          | Reflexion-style self-evaluating agents |

Each folder is desigend to be invidual runable entity for generating story through terminal interaction. Individual readme is inside the folder which consists the TODO, observation, purpose of the folder , how to replicate the folder, testing, workflow diagram and explanation, statistical_evaluation, personal comments, example of interaction (if its small enough) or generated story

##  Core Features

* **Chain-of-Thought (CoT)** reasoning modules
* **ReAct**-style interactive agents with tool use
* **Reflexion** agents with self-evaluation capabilities
* Modular architecture for easy experimentation
* Sampling strategies to test agent reasoning variance
* Frontend for visualization or interaction


## 📁 Archive

The `Archive/` directory includes deprecated experiments or alternative ideas kept for reference.

## 📸 Visuals

Diagrams and visualizations are available under `imgs/`.

## ✨ Acknowledgements

Inspired by recent advancements in interpretable agentic behavior and AI thought-chaining research.

---