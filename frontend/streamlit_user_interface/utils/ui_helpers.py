# utils/ui_helpers.py

import streamlit as st
from typing import List, Dict
from contextlib import contextmanager
import base64
from pathlib import Path

def _encode_image(image_path: str) -> str:
    """Loads an image and returns it as a base64 encoded data URI."""
    try:
        path = Path(image_path)
        # Determine mime type from file extension (e.g., 'gif', 'png')
        mime_type = f"image/{path.suffix.lstrip('.')}"
        with open(path, "rb") as f:
            data = base64.b64encode(f.read()).decode("utf-8")
        return f"data:{mime_type};base64,{data}"
    except (FileNotFoundError, OSError):
        return ""

@contextmanager
def lego_spinner(text: str = "Loading...", icon: str = "assets/gifs/lego_spinner.gif"):
    """
    Displays a custom Lego-themed spinner using an image or emoji and CSS animation.
    If 'icon' is a path to an image (like the default .gif), it will be used.
    Otherwise, the string is treated as an emoji.
    """
    icon_content = ""

    # Check if the icon is a file that exists
    if Path(icon).is_file():
        encoded_image = _encode_image(icon)
        if encoded_image:
            # Use image tag for the icon
            icon_content = f'<img src="{encoded_image}" alt="loading" style="width: 30px; height: 30px;">'
        else:
            icon_content = "🧱"  # Fallback to emoji if image fails to load
    else:
        icon_content = icon  # Treat as emoji text

    spinner_html = f"""
    <style>
    @keyframes spin {{
        0% {{ transform: rotate(0deg); }}
        100% {{ transform: rotate(360deg); }}
    }}
    .lego-spinner-icon {{
        display: inline-block;
        animation: spin 1.5s linear infinite;
        font-size: 24px;
        line-height: 1; /* Helps align image/emoji vertically */
    }}
    </style>
    <div style="display: flex; align-items: center; padding: 1rem 0;">
        <div class="lego-spinner-icon">{icon_content}</div>
        <span style="margin-left: 10px;">{text}</span>
    </div>
    """
    spinner_placeholder = st.empty()
    spinner_placeholder.markdown(spinner_html, unsafe_allow_html=True)
    try:
        yield
    finally:
        spinner_placeholder.empty()

def render_story_blog_style(elements: List[Dict]):
    """
    Renders a list of story elements as visually distinct 'story blocks'.
    
    Args:
        elements (List[Dict]): A list of story elements with keys: "type", "content", optionally "audio_path".
    """
    if not elements:
        st.info("Your story will appear here as you build it.")
        return

    for i, element in enumerate(elements):
        # Use st.container with a border to create a visual block for each element
        with st.container(border=True):
            if element["type"] == "text":
                # Display narration status icon in the top-right
                narration_status_icon = ""
                if element.get("audio_path"):
                    narration_status_icon = '<p style="text-align: right; margin-bottom: -2.5rem; opacity: 0.7;" title="Scene narrated">🎤</p>'
                else:
                    narration_status_icon = '<p style="text-align: right; margin-bottom: -2.5rem; opacity: 0.5;" title="Ready to narrate">💬</p>'
                st.markdown(narration_status_icon, unsafe_allow_html=True)

                st.markdown(f'<div style="padding-top: 1rem;">{element["content"]}</div>', unsafe_allow_html=True)

            elif element["type"] == "image":
                st.image(element["content"], use_column_width=True)
            if element.get("audio_path"):
                st.audio(element["audio_path"])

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
