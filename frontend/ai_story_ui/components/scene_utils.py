# only_agents/modules/utils/scene_utils.py

import os
import streamlit as st
from only_agents.modules.utils.scene_loader import SceneManager
from only_agents.modules.ui.scene_layout import render_typewriter_text

@st.cache_resource
def get_scene_manager(uuid: str):
    root = os.path.abspath(
        os.path.join(
            os.path.dirname(__file__),
            os.pardir, os.pardir, os.pardir
        )
    )
    story_path = os.path.join(root, "only_agents", "only_agents", f"final_story_{uuid}.json")
    return SceneManager(story_path)

def display_scene(scene_num: int):
    uuid = st.session_state.get("myuuid")
    if not uuid:
        st.error("No story session found.")
        return

    raw = get_scene_manager(uuid).get_scene(scene_num) or "[Scene not available]"
    # Strip any markdown fences
    if raw.strip().startswith("```"):
        raw = raw.replace("```json", "").replace("```", "").strip()

    st.markdown(f"## Scene {scene_num}")

    # Delegate layout + animation to scene_layout
    render_typewriter_text(raw, speed=0.25, max_width="60ch")
def create_scene_page(scene_num: int, custom_nav=False):
    def render_page():
        display_scene(scene_num)
        if custom_nav:
            _, mid, _ = st.columns([1,2,1])
            with mid:
                if st.button("Next ➡️", key=scene_num):
                    st.session_state.page_idx += 1
                    st.rerun()
    return render_page
