# only_agents/modules/utils/scene_utils.py

import os
import re
import time
import streamlit as st
from only_agents.modules.utils.scene_loader import SceneManager

@st.cache_resource
def get_scene_manager(uuid: str) -> SceneManager:
    """
    Point at the file demo2/only_agents/only_agents/final_story_<uuid>.json
    """
    # 1) Starting from this file, climb up to demo2/
    root = os.path.abspath(
        os.path.join(
            os.path.dirname(__file__),  # .../components
            os.pardir,                   # .../ai_story_ui
            os.pardir,                   # .../frontend
            os.pardir                    # .../demo2
        )
    )
    story_path = os.path.join(
        root,
        "only_agents",
        "only_agents",  # your folder structure
        f"final_story_{uuid}.json"
    )
    return SceneManager(story_path)

def display_scene(scene_num: int, speed: float = 0.15, max_width: str = "60ch"):
    """
    Fetches scene <scene_num> and types it out word-by-word.
    
    :param speed: seconds per word (0.15 ≈ 7 wpm)
    :param max_width: CSS max-width of the text block
    """
    uuid = st.session_state.get("myuuid")
    if not uuid:
        st.error("No story session found. Please generate a story first.")
        return

    mgr = get_scene_manager(uuid)
    raw = mgr.get_scene(scene_num) or "[Scene not available]"

    # strip any ```json … ``` fences
    if raw.strip().startswith("```"):
        raw = re.sub(r"^```.*?```", "", raw, flags=re.S).strip()

    st.markdown(f"## Scene {scene_num}")
    # center & fix width
    st.markdown(
        f"""<div style="max-width:{max_width};margin:2rem auto;line-height:1.6;">""",
        unsafe_allow_html=True
    )

    placeholder = st.empty()
    text = ""
    # split into “word + trailing space/punct”
    for token in re.findall(r"\S+\s*", raw):
        text += token
        placeholder.markdown(text)
        time.sleep(speed)

    st.markdown("</div>", unsafe_allow_html=True)

def create_scene_page(scene_num: int, custom_nav: bool = False):
    """
    Returns a function you can call in your Streamlit app to render Scene <scene_num>.
    """
    def render_page():
        display_scene(scene_num)
        if custom_nav:
            _, mid, _ = st.columns([1, 2, 1])
            with mid:
                if st.button("Next ➡️", key=f"next_{scene_num}"):
                    st.session_state.page_idx += 1
                    st.rerun()
    return render_page
