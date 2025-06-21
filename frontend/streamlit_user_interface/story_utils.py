# story_utils.py
from llm_client import LLMClient
from typing import List, Generator, Optional

def generate_heroic_arc_seed(
    llm_client: LLMClient, # No changes needed in this file
    character_name: Optional[str],
    character_role: Optional[str],
    character_traits: Optional[str],
    story_themes: Optional[List[str]],
    story_genre: Optional[str],
    story_tone: Optional[str],
    target_audience: Optional[str],
    setting_snippet: Optional[str],
    opening_prompt_idea: Optional[str],
    temperature: Optional[float] = None,
    max_tokens: Optional[int] = None
) -> Generator[str, None, None]:
    """
    Generates a story seed using the LLM based on a heroic arc framework.

    Args:
        llm_client: An instance of LLMClient.
        character_name: The name of the character.
        character_role: The role or archetype of the character.
        character_traits: Comma-separated traits of the character.
        story_themes: A list of themes for the story.
        story_genre: The genre of the story.
        story_tone: The desired tone of the story.
        target_audience: The intended audience for the story.
        setting_snippet: A brief description of the story's primary setting.
        opening_prompt_idea: A user-provided idea or sentence to start the story.
        temperature: The temperature setting for the LLM.
        max_tokens: The maximum number of tokens for the LLM response.

    Returns:
        A generator yielding chunks of the story.
    """
    theme_str = ", ".join(story_themes) if story_themes else "a mysterious"
    traits_str = character_traits if character_traits else "not specified"
    name_str = character_name if character_name else "Our Hero"
    role_str = character_role if character_role else "an individual on the cusp of an adventure"
    genre_str = story_genre if story_genre else "an interesting"
    tone_str = story_tone if story_tone else "a compelling"
    audience_str = target_audience if target_audience else "a general"
    opening_idea_str = opening_prompt_idea if opening_prompt_idea else "A new adventure is about to begin."
    setting_str = setting_snippet if setting_snippet else "an intriguing world"

    structured_prompt = f"""
You are a master storyteller. Your task is to craft an engaging opening (a few paragraphs) for a new story,
following the initial stages of a heroic arc.

Character Details:
- Name: {name_str}
- Role/Archetype: {role_str}
- Key Traits: {traits_str}

Story Elements:
- Genre: {genre_str}
- Tone: {tone_str}
- Target Audience: {audience_str}
- Core Themes: {theme_str}
- Setting Snippet: {setting_str}
- User's Initial Idea for the Opening: "{opening_idea_str}"

Narrative Structure for the Opening:
1.  **The Ordinary World:** Briefly introduce {name_str} in their everyday life.
    Showcase their environment, perhaps hinting at their traits and how the {theme_str} setting subtly influences their existence.
    If the user's initial idea ("{opening_idea_str}") fits as a starting point for the ordinary world, you can begin there or weave it in.

2.  **The Call to Adventure:** Introduce a specific event, discovery, problem, or piece of information
    (this could be directly inspired by or an expansion of "{opening_idea_str}")
    that disrupts the ordinary world and presents a clear challenge, mystery, or opportunity.

3.  **Initial Reaction/Hesitation (Optional but good):** Briefly show {name_str}'s
    initial thoughts or feelings about this call. It could be excitement, fear, curiosity, or reluctance.
    This should lead towards an impending decision or the next step.

Weave these elements into a cohesive and captivating narrative.
The story should be appropriate for the specified {audience_str} audience, maintain a {tone_str} tone, and fit within the {genre_str} genre.
The setting should be based on or inspired by: {setting_str}.
The goal is to produce a compelling story seed.
"""

    messages = [{"role": "user", "content": structured_prompt}]
    return llm_client.stream_chat(
        messages,
        temperature=temperature,
        max_tokens=max_tokens
    )