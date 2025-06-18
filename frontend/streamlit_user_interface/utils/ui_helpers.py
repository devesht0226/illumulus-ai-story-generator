# utils/ui_helpers.py

import streamlit as st
from typing import List, Dict


def render_story_blog_style(elements: List[Dict]):
    """
    Renders a list of story elements (text, image, audio) in blog-style format on the Streamlit app.
    
    Args:
        elements (List[Dict]): A list of story elements with keys: "type", "content", optionally "audio_path".
    """
    if not elements:
        st.info("Your story will appear here as you build it.")
        return

    for i, element in enumerate(elements):
        if element["type"] == "text":
            st.markdown(element["content"])
        elif element["type"] == "image":
            st.image(element["content"], use_column_width=True, caption=f"Illustration for scene {i//2 + 1}")

        if element.get("audio_path"):
            st.audio(element["audio_path"])

        st.markdown("---")


def get_concatenated_story_text(elements: List[Dict]) -> str:
    """
    Extracts and concatenates all text elements from a list of story elements.

    Args:
        elements (List[Dict]): A list of story elements.

    Returns:
        str: The concatenated story text.
    """
    text_parts = [el["content"] for el in elements if el["type"] == "text"]
    return "\n\n".join(text_parts)
