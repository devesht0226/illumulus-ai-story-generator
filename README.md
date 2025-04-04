# Project Illumulus SS25

## 🌟 What is Illumulus?

**Illumulus** is an interactive storytelling machine that helps users turn ideas into illustrated fictional stories.

In its current version:
- Users provide three custom **headlines** (prompts).
- For each headline, the app generates:
  - A **textual paragraph** of the story.
  - An **illustration** matching the paragraph.

---

### 📸 Example Images

![Users with Illumulus](imgs/csm_tmue_illumulus_in_action_users.jpg)  
*Users interacting with Illumulus*

![Story Printouts](imgs/csm_tmue_illumulus_in_action_printed_stories.jpg)  
*Printed Illumulus stories*

![System Architecture](imgs/illumulus_architecture_current.PNG)  
*Current story generation architecture*

---

## 🎯 High-Level Project Goals

### 1. 🔧 Get Illumulus Running Locally
- Clone & explore the current version:  
  👉 https://git.webis.de/code-research/text-synthesis/illumulus-demo

---

### 2. ✨ Improve Story Quality
Current stories often lack **message depth** and **text-image coherence**. Let’s improve that:

#### A. Message Integration
- How can we embed a meaningful message into the plot?
- Consider re-using the same message across paragraphs.
- Look for research & ideas in related papers.

#### B. Story Plot Creation
How should the narrative be structured?

- **Graph-based storytelling:**  
  📄 [PlotMachines (2020)](https://arxiv.org/pdf/2009.04508)

- **Bullet-point-to-text generation**

- **Image-first storytelling:**  
  📄 [VisionGen (2023)](https://aclanthology.org/2023.findings-emnlp.386.pdf)

#### C. Image Generation
- Improve **prompt engineering**.
- Experiment with **better stable diffusion models**.

---

### 3. 🎭 Entertaining Demo for Summaery
- Remove the current pre-selected characters.
- Ensure image coherence through improved design or model use.

---

### 4. 📊 Create a Feedback Dataset
- Gather ongoing user feedback on generated stories and images.

---

## ✅ Immediate TODOs

- [ ] Add your **Discord handle** as a commit to this README.
- [ ] Review both research papers mentioned above.
- [ ] Choose a task from the project goals above and begin exploration.

---

## 💬 Contributions Welcome
We’re excited for your ideas and improvements. Let’s make Illumulus more magical!
