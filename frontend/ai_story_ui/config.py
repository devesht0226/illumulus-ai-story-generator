# Centralized configuration for the AI Story UI application.

# Default parameters for the story generation language model.
# These values can be tuned to affect the creativity, coherence,
# and length of the generated story.
STORY_GENERATION_DEFAULTS = {
    "max_tokens": 400,
    "temperature": 0.7,
    "top_p": 1.0,
    "freq_penalty": 0.0,
    "pres_penalty": 0.0,
}