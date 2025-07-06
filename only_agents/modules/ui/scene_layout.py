import re
import time
import streamlit as st

# -----------------------------------------------------------------------------
# Module: only_agents/modules/ui/scene_layout.py
# Contains reusable UI components for scene pages, separate from business logic
# -----------------------------------------------------------------------------

def render_typewriter_text(
    text: str,
    speed: float
) -> None:
    """
    Reveal `text` word-by-word in a single Streamlit placeholder.

    :param text: The text to display.
    :param speed: Seconds to wait after each word.
    """
    placeholder = st.empty()
    buffer = ""
    tokens = re.findall(r"\S+\s*", text)
    for token in tokens:
        buffer += token
        placeholder.markdown(buffer)
        time.sleep(speed)


def render_scene_layout(
    image_url: str,
    text: str,
    speed: float = 0.15,
    max_width: str = "60ch",
    buttons: list[dict] = None,
    container_style: str = None
) -> dict:
    """
    Render a scene with an optional image on the left, typewriter text on the right,
    and optional buttons below.

    :param image_url: URL or local path of the image to display on the left. Can be empty or None.
    :param text: The full, unwrapped scene text.
    :param speed: Seconds per word for typewriter effect.
    :param max_width: CSS max-width for text container.
    :param buttons: List of dicts with {'label': str, 'key': str (optional)}.
    :param container_style: Extra inline CSS for the text container.
    :return: Dict mapping button label to True if pressed.
    """
    # Layout: two columns (image | text)
    cols = st.columns([1, 2])
    with cols[0]:
        if image_url:
            try:
                st.image(image_url, use_container_width=True)
            except Exception:
                st.warning("Could not load image.")
        else:
            # placeholder when no image
            st.empty()
    with cols[1]:
        style = (
            f"max-width:{max_width}; margin:1rem auto; line-height:1.6;"
            f" font-family:'Courier New',monospace; white-space:pre-wrap;"
            f" {container_style or ''}"
        )
        st.markdown(f'<div style="{style}">', unsafe_allow_html=True)
        render_typewriter_text(text, speed)
        st.markdown("</div>", unsafe_allow_html=True)

    # Render buttons below
    pressed = {}
    if buttons:
        btn_cols = st.columns(len(buttons))
        for col, btn in zip(btn_cols, buttons):
            label = btn.get("label", "")
            key = btn.get("key", label)
            with col:
                pressed[label] = st.button(label, key=key)
    return pressed
