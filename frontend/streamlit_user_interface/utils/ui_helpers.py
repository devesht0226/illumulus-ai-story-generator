# utils/ui_helpers.py

import streamlit as st
from typing import List, Dict
from contextlib import contextmanager
import base64
from pathlib import Path

# Duplicated from style_utils to avoid circular import
def _darken_color(hex_color: str, amount: float = 0.2) -> str:
    """Darkens a hex color by a given amount."""
    hex_color = hex_color.lstrip('#')
    if len(hex_color) == 3:
        hex_color = "".join([c*2 for c in hex_color])
    
    if len(hex_color) != 6:
        return "#555555"

    try:
        rgb = tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))
        darker_rgb = tuple(max(0, int(c * (1 - amount))) for c in rgb)
        return f"#{darker_rgb[0]:02x}{darker_rgb[1]:02x}{darker_rgb[2]:02x}"
    except ValueError:
        return "#555555"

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
    Renders a list of story elements as visually distinct 'story blocks'
    with alternating background colors for text.
    
    Args:
        elements (List[Dict]): A list of story elements with keys: "type", "content", optionally "audio_path".
    """
    if not elements:
        st.info("Your story will appear here as you build it.")
        return

    # Pastel versions of classic Lego colors
    lego_colors = [
        "#FFD6D6", # Light Red
        "#D6E4FF", # Light Blue
        "#D6FFD6", # Light Green
        "#FFFFD6", # Light Yellow
    ]
    text_color = "#1B1B1B" # Dark gray for readability
    color_index = 0

    for i, element in enumerate(elements):
        # Add a class to the last element for a "fade-in" animation
        animation_class = "newly-added" if i == len(elements) - 1 else ""

        if element["type"] == "text":
            bg_color = lego_colors[color_index % len(lego_colors)]
            border_color = _darken_color(bg_color, 0.2)
            color_index += 1 # Only increment color for text blocks

            narration_status_icon = ""
            if element.get("audio_path"):
                narration_status_icon = '<p style="float: right; margin: -10px 0 0 0; opacity: 0.7;" title="Scene narrated">🎤</p>'
            else:
                narration_status_icon = '<p style="float: right; margin: -10px 0 0 0; opacity: 0.5;" title="Ready to narrate">💬</p>'

            st.markdown(f"""
            <div class="{animation_class} story-text-block" style="background-color: {bg_color}; border: 2px solid {border_color}; border-radius: 5px; padding: 1rem; margin-bottom: 1rem; color: {text_color}; box-shadow: 0 2px 4px rgba(0,0,0,0.05);">
                {narration_status_icon}
                <div style="padding-top: 0.5rem;">{element["content"]}</div>
            </div>
            """, unsafe_allow_html=True)

            if element.get("audio_path"):
                st.audio(element["audio_path"])

        elif element["type"] == "image":
            # For images, we wrap the container in a div to apply the animation.
            st.markdown(f'<div class="{animation_class}">', unsafe_allow_html=True)
            with st.container(border=True): # border=True gives it the nice blocky look, use_container_width fills the column
                st.image(element["content"], use_container_width=True)
            st.markdown('</div>', unsafe_allow_html=True)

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
