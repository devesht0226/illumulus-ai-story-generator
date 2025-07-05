import os
import re
import streamlit as st
from pathlib import Path
from only_agents.modules.utils.scene_loader import SceneManager
from only_agents.modules.ui.scene_layout import render_scene_layout

# Resolve project root for app (demo2/)
BASE_ROOT = Path(__file__).resolve().parents[3]
# Pipeline root where final_story_*.json and generated_images reside
PIPELINE_ROOT = BASE_ROOT  / 'only_agents' / 'only_agents'

@st.cache_resource
def get_scene_manager(uuid: str) -> SceneManager:
    story_path = PIPELINE_ROOT / f"final_story_{uuid}.json"
    return SceneManager(str(story_path))


def display_scene(scene_num: int, speed: float = 0.25) -> dict:
    uuid = st.session_state.get("myuuid")
    if not uuid:
        st.error("No story session found. Please generate a story first.")
        return {}

    mgr = get_scene_manager(uuid)
    scene = mgr.get_scene(scene_num)
    if not scene:
        st.error(f"Scene {scene_num} not found.")
        return {}

    # Determine image URL or path
    image_rel = scene.get("image", "")
    image_path = None
    if image_rel.startswith("http"):
        image_path = image_rel
    else:
        # Try possible bases: BASE_ROOT, PIPELINE_ROOT, and DOUBLE nested
        candidates = [
            BASE_ROOT / image_rel,
            PIPELINE_ROOT / image_rel,
            PIPELINE_ROOT / 'only_agents' / image_rel,
        ]
        for p in candidates:
            if p and isinstance(p, Path) and p.exists():
                image_path = str(p)
                break
        if not image_path:
            st.error(f"Could not find image file: {image_rel}")
            image_path = ""

    # Prepare text
    paragraphs = scene.get("paragraphs", [])
    text = "\n\n".join(paragraphs)
    text = re.sub(r"^```.*?```", "", text, flags=re.S).strip()

    # Buttons
    buttons = [{"label": "Next Scene ➡️", "key": f"btn_next_{scene_num}"}]

    # Render layout
    pressed = render_scene_layout(
        image_url=image_path,
        text=text,
        speed=speed,
        max_width="60ch",
        buttons=buttons
    )
    return pressed


def create_scene_page(scene_num: int, custom_nav: bool = False):
    def render_page():
        st.markdown(f"## Scene {scene_num}")
        pressed = display_scene(scene_num)
        if custom_nav and pressed.get("Next Scene ➡️"):
            st.session_state.page_idx += 1
            st.rerun()
    return render_page
