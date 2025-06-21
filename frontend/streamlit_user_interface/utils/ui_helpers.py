# utils/ui_helpers.py

import streamlit as st
from typing import List, Dict
from contextlib import contextmanager
import base64
from pathlib import Path # No changes needed in this file
import streamlit as st # Import st for session_state
import random # For random choices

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

def _generate_comic_layouts():
    """
    Generates a list of layout decisions for each block of story content.
    This is stored in session state to ensure layouts are consistent across reruns.
    """
    layouts = []
    i = 0
    elements = st.session_state.story_scenes
    while i < len(elements):
        current_element = elements[i]
        next_element = elements[i + 1] if (i + 1) < len(elements) else None

        if current_element["type"] == "text" and next_element and next_element["type"] == "image":
            # This is a text-image pair
            layout_choice = random.choice(["text_left_image_right", "image_left_text_right"])
            layouts.append({"type": "pair", "order": layout_choice})
            i += 2
        else:
            # This is a single element (text or image)
            content_type = current_element["type"]
            alignment_choice = random.choice(["full", "left", "right", "center"])
            layouts.append({"type": "single", "content_type": content_type, "alignment": alignment_choice})
            i += 1
    st.session_state.comic_layouts = layouts

def _render_text_panel(element: Dict):
    """
    Renders a single text panel for the comic layout.
    """
    narration_status_icon = ""
    if element.get("audio_path"):
        narration_status_icon = '<p class="narration-icon narrated" title="Scene narrated">🎤</p>'
    else:
        narration_status_icon = '<p class="narration-icon not-narrated" title="Ready to narrate">💬</p>'

    # The styling is handled by the .comic-text-panel CSS class
    st.markdown(f"""
    <div class="comic-text-panel">
        {narration_status_icon}
        <div class="comic-text-content">{element["content"]}</div>
    </div>
    """, unsafe_allow_html=True)

    if element.get("audio_path"):
        st.audio(element["audio_path"])
    
    if st.session_state.get("comic_layouts") and st.session_state.comic_layouts[st.session_state.get("current_comic_layout_index", 0)]["type"] == "single":
        st.markdown("<div style='height: 10px;'></div>", unsafe_allow_html=True)

def _render_image_panel(element: Dict):
    """
    Renders a single image panel for the comic layout.
    """
    st.image(element["content"], use_container_width=True)
    if st.session_state.get("comic_layouts") and st.session_state.comic_layouts[st.session_state.get("current_comic_layout_index", 0)]["type"] == "single":
        st.markdown("<div style='height: 10px;'></div>", unsafe_allow_html=True)

def render_comic_book_style(elements: List[Dict]):
    """
    Renders story elements in a dynamic, comic-book-style layout.
    """
    if not elements:
        st.info("Your story will appear here as you build it.")
        return

    num_blocks = 0
    temp_i = 0
    while temp_i < len(elements):
        if elements[temp_i]["type"] == "text" and (temp_i + 1) < len(elements) and elements[temp_i + 1]["type"] == "image":
            num_blocks += 1
            temp_i += 2
        else:
            num_blocks += 1
            temp_i += 1

    if not st.session_state.get("comic_layouts") or len(st.session_state.comic_layouts) != num_blocks:
        _generate_comic_layouts()

    layout_index = 0
    element_index = 0
    while element_index < len(elements):
        current_layout = st.session_state.comic_layouts[layout_index]
        
        animation_class = ""
        if layout_index == len(st.session_state.comic_layouts) - 1:
            animation_class = "newly-added"

        st.session_state.current_comic_layout_index = layout_index

        if current_layout["type"] == "pair":
            current_element = elements[element_index]
            next_element = elements[element_index + 1]
            st.markdown(f'<div class="comic-row {animation_class}">', unsafe_allow_html=True)
            col1, col2 = st.columns([1, 1], gap="medium")
            if current_layout["order"] == "text_left_image_right":
                with col1:
                    _render_text_panel(current_element)
                with col2:
                    _render_image_panel(next_element)
            else:
                with col1:
                    _render_image_panel(next_element)
                with col2:
                    _render_text_panel(current_element)
            st.markdown('</div>', unsafe_allow_html=True)
            element_index += 2
        else:
            current_element = elements[element_index]
            st.markdown(f'<div class="comic-row {animation_class}">', unsafe_allow_html=True)
            
            if current_layout["alignment"] == "full":
                if current_element["type"] == "text":
                    _render_text_panel(current_element)
                elif current_element["type"] == "image":
                    _render_image_panel(current_element)
            elif current_layout["alignment"] == "left":
                col1, _ = st.columns([2, 1], gap="medium")
                with col1:
                    if current_element["type"] == "text":
                        _render_text_panel(current_element)
                    elif current_element["type"] == "image":
                        _render_image_panel(current_element)
            elif current_layout["alignment"] == "right":
                _, col2 = st.columns([1, 2], gap="medium")
                with col2:
                    if current_element["type"] == "text":
                        _render_text_panel(current_element)
                    elif current_element["type"] == "image":
                        _render_image_panel(current_element)
            elif current_layout["alignment"] == "center":
                _, col_center, _ = st.columns([1, 2, 1], gap="medium")
                with col_center:
                    if current_element["type"] == "text":
                        _render_text_panel(current_element)
                    elif current_element["type"] == "image":
                        _render_image_panel(current_element)
            st.markdown('</div>', unsafe_allow_html=True)
            element_index += 1
        layout_index += 1
    st.session_state.current_comic_layout_index = 0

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
