# utils/ui_helpers.py

import streamlit as st
from typing import List, Dict
from contextlib import contextmanager
import base64
from pathlib import Path
from utils.constants import VIBRANT_LEGO_COLORS # Import the new color list
from components.style_utils import _encode_audio # For autoplay audio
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

def _get_contrasting_text_color(hex_color: str) -> str:
    """
    Determines if a hex color is light or dark and returns a contrasting text color.
    Returns '#1B1B1B' (dark) for light backgrounds, and '#FFFFFF' (white) for dark backgrounds.
    """
    hex_color = hex_color.lstrip('#')
    if len(hex_color) == 3:
        hex_color = "".join([c*2 for c in hex_color])
    
    if len(hex_color) != 6:
        return "#1B1B1B" # Fallback to dark text

    try:
        r = int(hex_color[0:2], 16)
        g = int(hex_color[2:4], 16)
        b = int(hex_color[4:6], 16)
        brightness = ((r * 299) + (g * 587) + (b * 114)) / 1000
        return '#1B1B1B' if brightness > 150 else '#FFFFFF'
    except ValueError:
        return "#1B1B1B"

def _lighten_color(hex_color: str, amount: float = 0.85) -> str:
    """Lightens a hex color by a given amount. Returns a very light shade."""
    hex_color = hex_color.lstrip('#')
    if len(hex_color) == 3:
        hex_color = "".join([c*2 for c in hex_color])
    
    if len(hex_color) != 6:
        return "transparent"

    try:
        rgb = tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))
        lighter_rgb = tuple(min(255, int(c + (255 - c) * amount)) for c in rgb)
        return f"#{lighter_rgb[0]:02x}{lighter_rgb[1]:02x}{lighter_rgb[2]:02x}"
    except ValueError:
        return "transparent"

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
        row_bg_color = _lighten_color(random.choice(VIBRANT_LEGO_COLORS))
        current_element = elements[i]
        next_element = elements[i + 1] if (i + 1) < len(elements) else None

        if current_element["type"] == "text" and next_element and next_element["type"] == "image":
            # This is a text-image pair
            order_choice = random.choice(["text_left_image_right", "image_left_text_right"])
            # Introduce varied column ratios for pairs
            ratios_choice = random.choice([
                [1, 1],       # Equal
                [0.8, 1.2],   # Subtle variation
                [1.2, 0.8],   # Subtle variation
                [0.7, 1.3],   # Noticeable difference
                [1.3, 0.7],   # Noticeable difference
                [0.6, 1.4],   # Strong difference
                [1.4, 0.6],   # Strong difference
                [0.5, 1.5],   # Very dramatic difference
                [1.5, 0.5],   # Very dramatic difference
            ])
            # Add a chance for a special layout style to break the grid
            style_variant = random.choice([None, None, "offset_vertical"]) # ~33% chance for offset
            layouts.append({"type": "pair", "order": order_choice, "ratios": ratios_choice, "style_variant": style_variant, "row_bg_color": row_bg_color})
            i += 2
        else:
            # This is a single element (text or image)
            content_type = current_element["type"]
            
            # Allow images to have a full bleed option
            if content_type == "image":
                # Add "bleed_full_width" with a small chance
                alignment_options = ["full", "left", "right", "center", "narrow_left", "narrow_right", "wide_center", "bleed_full_width"]
                alignment_choice = random.choices(alignment_options, weights=[10, 10, 10, 10, 5, 5, 5, 2], k=1)[0]
            else: # Text panels cannot bleed
                alignment_options = ["full", "left", "right", "center", "narrow_left", "narrow_right", "wide_center"]
                alignment_choice = random.choice(alignment_options)

            ratios = None
            if alignment_choice == "full":
                ratios = [1]
            elif alignment_choice == "left":
                ratios = random.choice([[0.7, 0.3], [0.6, 0.4], [0.8, 0.2]])
            elif alignment_choice == "right":
                ratios = random.choice([[0.3, 0.7], [0.4, 0.6], [0.2, 0.8]])
            elif alignment_choice == "center":
                ratios = random.choice([[0.2, 0.6, 0.2], [0.1, 0.8, 0.1], [0.3, 0.4, 0.3]])
            elif alignment_choice == "narrow_left": # A smaller panel on the left, with more empty space
                ratios = [0.4, 0.6]
            elif alignment_choice == "narrow_right": # A smaller panel on the right, with more empty space
                ratios = [0.6, 0.4]
            elif alignment_choice == "wide_center": # A wider panel in the center, with less empty space
                ratios = [0.05, 0.9, 0.05]

            layouts.append({"type": "single", "content_type": content_type, "alignment": alignment_choice, "ratios": ratios, "row_bg_color": row_bg_color})
            i += 1
    st.session_state.comic_layouts = layouts

def _render_text_panel(element: Dict, element_index: int):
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

    audio_path = element.get("audio_path")
    if audio_path:
        # Check if this scene's audio should be autoplayed
        if st.session_state.get("autoplay_audio_scene_index") == element_index:
            audio_data_uri = _encode_audio(audio_path)
            if audio_data_uri:
                autoplay_html = f'<audio autoplay src="{audio_data_uri}"></audio>'
                st.markdown(autoplay_html, unsafe_allow_html=True)
            
            # Reset the flag so it doesn't autoplay on the next rerun
            st.session_state.autoplay_audio_scene_index = None
        else:
            st.audio(audio_path)
    
    if st.session_state.get("comic_layouts") and st.session_state.comic_layouts[st.session_state.get("current_comic_layout_index", 0)]["type"] == "single":
        st.markdown("<div style='height: 10px;'></div>", unsafe_allow_html=True)

def _render_image_panel(element: Dict, element_index: int):
    """
    Renders a single image panel for the comic layout.
    """
    st.image(element["content"], use_container_width=True)
    lore = element.get("lore")
    if lore:
        # We use a unique key based on the element's index in the story_scenes list
        if st.button("🔍 Reveal Secret", key=f"lore_{element_index}", use_container_width=True, help="Click to reveal a hidden detail about this scene."):
            st.toast(f"🤫 {lore}", icon="🔍")

    if st.session_state.get("comic_layouts") and st.session_state.comic_layouts[st.session_state.get("current_comic_layout_index", 0)]["type"] == "single":
        st.markdown("<div style='height: 10px;'></div>", unsafe_allow_html=True)

def _render_filler_element():
    """Renders a decorative filler element in an empty column."""
    fillers = [
        {"type": "text", "content": "POW!", "class": "filler-pow"},
        {"type": "text", "content": "BAM!", "class": "filler-bam"},
        {"type": "text", "content": "...", "class": "filler-dots"},
        {"type": "icon", "content": "✨", "class": "filler-sparkle"},
        {"type": "icon", "content": "💭", "class": "filler-thought"},
    ]
    # Give a higher chance for no filler to keep it subtle
    if random.random() > 0.6:
        filler = random.choice(fillers)
        st.markdown(f'<div class="filler-element {filler["class"]}"><span>{filler["content"]}</span></div>', unsafe_allow_html=True)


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
            panel_color = random.choice(VIBRANT_LEGO_COLORS)
            text_color = _get_contrasting_text_color(panel_color)
            row_bg_color = current_layout.get("row_bg_color", "transparent")
            current_element = elements[element_index]
            next_element = elements[element_index + 1]
            
            style_class = ""
            if current_layout.get("style_variant") == "offset_vertical":
                style_class = "comic-row-offset"

            st.markdown(f'<div class="comic-row {animation_class} {style_class}" style="--panel-color: {panel_color}; --text-color: {text_color}; --row-bg-color: {row_bg_color};">', unsafe_allow_html=True)
            col1, col2 = st.columns(current_layout["ratios"], gap="small") # Use dynamic ratios
            if current_layout["order"] == "text_left_image_right":
                with col1:
                    _render_text_panel(current_element, element_index)
                with col2:
                    _render_image_panel(next_element, element_index + 1)
            else:
                with col1:
                    _render_image_panel(next_element, element_index + 1)
                with col2:
                    _render_text_panel(current_element, element_index)
            st.markdown('</div>', unsafe_allow_html=True)
            element_index += 2
        else:
            current_element = elements[element_index]
            
            if current_layout["alignment"] == "bleed_full_width":
                # Special case for full-bleed images, which don't get a colored row background
                st.markdown(f'<div class="comic-row {animation_class}">', unsafe_allow_html=True)
                st.markdown('<div class="comic-bleed-image">', unsafe_allow_html=True)
                _render_image_panel(current_element, element_index)
                st.markdown('</div></div>', unsafe_allow_html=True)
            else:
                panel_color = random.choice(VIBRANT_LEGO_COLORS)
                text_color = _get_contrasting_text_color(panel_color)
                row_bg_color = current_layout.get("row_bg_color", "transparent")
                st.markdown(f'<div class="comic-row {animation_class}" style="--panel-color: {panel_color}; --text-color: {text_color}; --row-bg-color: {row_bg_color};">', unsafe_allow_html=True)
            
                if current_layout["alignment"] == "full":
                    if current_element["type"] == "text":
                        _render_text_panel(current_element, element_index)
                    elif current_element["type"] == "image":
                        _render_image_panel(current_element, element_index)
                elif current_layout["alignment"] == "left":
                    col1, col_filler = st.columns(current_layout["ratios"], gap="medium")
                    with col1:
                        if current_element["type"] == "text":
                            _render_text_panel(current_element, element_index)
                        elif current_element["type"] == "image":
                            _render_image_panel(current_element, element_index)
                    with col_filler:
                        _render_filler_element()
                elif current_layout["alignment"] == "right":
                    col_filler, col2 = st.columns(current_layout["ratios"], gap="medium")
                    with col_filler:
                        _render_filler_element()
                    with col2:
                        if current_element["type"] == "text":
                            _render_text_panel(current_element, element_index)
                        elif current_element["type"] == "image":
                            _render_image_panel(current_element, element_index)
                elif current_layout["alignment"] == "center":
                    _, col_center, _ = st.columns(current_layout["ratios"], gap="medium")
                    with col_center:
                        if current_element["type"] == "text":
                            _render_text_panel(current_element, element_index)
                        elif current_element["type"] == "image":
                            _render_image_panel(current_element, element_index)
                elif current_layout["alignment"] == "narrow_left":
                    col1, _ = st.columns(current_layout["ratios"], gap="medium")
                    with col1:
                        if current_element["type"] == "text":
                            _render_text_panel(current_element, element_index)
                        elif current_element["type"] == "image":
                            _render_image_panel(current_element, element_index)
                elif current_layout["alignment"] == "narrow_right":
                    _, col2 = st.columns(current_layout["ratios"], gap="medium")
                    with col2:
                        if current_element["type"] == "text":
                            _render_text_panel(current_element, element_index)
                        elif current_element["type"] == "image":
                            _render_image_panel(current_element, element_index)
                elif current_layout["alignment"] == "wide_center":
                    _, col_center, _ = st.columns(current_layout["ratios"], gap="medium")
                    with col_center:
                        if current_element["type"] == "text":
                            _render_text_panel(current_element, element_index)
                        elif current_element["type"] == "image":
                            _render_image_panel(current_element, element_index)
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
