# Project Illumulus SS25

## 🌟 What is Illumulus?

**Illumulus** is an interactive storytelling machine that transforms user ideas into illustrated fictional stories.

In its current version:
- Users input three custom **headlines** (story prompts).
- For each headline, the system generates:
  - A **text paragraph** narrating the story.
  - An **illustration** aligned with the paragraph.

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

### 1. 🔧 Run Illumulus Locally
- Clone and explore the current version:  
  👉 https://git.webis.de/code-research/text-synthesis/illumulus-demo

---

### 2. ✨ Improve Story Quality

The current output lacks **narrative depth** and **alignment between text and images**. Let’s address this in three key areas:

#### A. Message Integration
- How can we embed **a central theme or message** across all story paragraphs?
- Can the story evolve around a consistent moral or emotional arc?
- Explore relevant storytelling theory or NLP literature.

#### B. Story Plot Creation
How should we construct more coherent and compelling narratives?

- **Graph-based story planning**  
  📄 [PlotMachines (2020)](https://arxiv.org/pdf/2009.04508)

- **Bullet-point to narrative generation**  
  > 💡 *Look for papers or tools that explore structured-to-freeform narrative generation.*

- **Image-first storytelling**  
  📄 [VisionGen (2023)](https://aclanthology.org/2023.findings-emnlp.386.pdf)

#### C. Image Generation
- Improve **prompt engineering** for better alignment with text.
- Experiment with **alternative diffusion models** or fine-tuned pipelines.

---

### 3. 🎭 Engaging Demo for Summaery

- Replace pre-selected characters with dynamic, user-defined options.
- Ensure image coherence using better prompts or story-grounded generation.

---

### 4. 📊 Build Feedback Dataset & Publish Findings

- Collect real-time user feedback on the generated paragraphs and images.
- Use this data to train or fine-tune models.
- Package the dataset and evaluation protocol into a research publication.

---

## ✅ Immediate TODOs

- [ ] Add your **Discord handle** as a commit to this README.
- [ ] Read both linked research papers.
- [ ] Pick a sub-task from the goals above and begin exploration.

---

## 📚 Additional Resources

- **Survey:** *What Makes a Good Story and How Can We Measure It?*  
  📄 https://arxiv.org/pdf/2408.14622


---

## Discord username

Aditya Kumar Gupta
Discord username: random_butter

Shravan Yeliyur Ravi
Discord username: shravanyeliyurravi_06151

Aishwarya Girish Kole
Discord username: aishwarya_gk

Syed Wali Ahmad Rizvi
Discord username: waliriz

---

## Documentation tools
[Weekly meeting pre and post points](https://docs.google.com/document/d/1yOPmTWPE1kDDbto1Rroj1MVtXcVD1ipGMX-pUZQnJIQ/edit?tab=t.0)
