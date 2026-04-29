# Example outputs (for visitors / grading)

These files are **sanitized samples** so anyone opening the GitHub repo can see what the app produces **without** cloning large runtime folders.

| Path | What it is |
|------|----------------|
| `sample_generated_story/` | One `story.json` plus small placeholder scene images — same shape as `only_agents/generated_stories/<uuid>/` after a real run. |
| `feedback.example.csv` | Example rows in the same format as the Streamlit feedback export (`Story Title`, empathy/engagement/surprise scores, comment). |
| `storybook.example.pdf` | Short demo PDF showing what an exported “storybook” can look like (not tied to a specific run). |

Real runs still write to `only_agents/generated_stories/`, `frontend/ai_story_ui/feedback.csv`, and `storybook.pdf` locally; those paths stay **gitignored** to avoid noise and secrets.
