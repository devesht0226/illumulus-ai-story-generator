import os
import re
import streamlit as st
from pathlib import Path
from only_agents.modules.utils.scene_loader import SceneManager
from only_agents.modules.ui.scene_layout import render_scene_layout

# Resolve project root for app (demo2/)
BASE_ROOT = Path(__file__).resolve().parents[3]
# The root directory for the pipeline, where generated stories and images are stored.
PIPELINE_ROOT = BASE_ROOT / 'only_agents'

@st.cache_resource
def get_scene_manager(uuid: str) -> SceneManager | None:
    """
    Loads the SceneManager for a given UUID, with error handling for missing
    or corrupt files. Returns None if loading fails.
    """
    story_path = PIPELINE_ROOT / f"final_story_{uuid}.json"
    if not story_path.exists():
        st.error(f"Story file not found for this session: {story_path.name}")
        return None
    try:
        return SceneManager(str(story_path))
    except Exception as e:
        st.error(f"Failed to load or parse story file: {e}")
        return None


def display_scene(scene_num: int, speed: float = 0.0, buttons: list | None = None) -> dict:
    uuid = st.session_state.get("myuuid")
    if not uuid:
        st.error("No story session found. Please generate a story first.")
        return {}

    mgr = get_scene_manager(uuid)
    if not mgr or not (scene := mgr.get_scene(scene_num)):
        st.error(f"Scene {scene_num} not found.")
        return {}

    # Determine image URL or path
    image_rel = scene.get("image", "")
    image_path = None
    if image_rel.startswith("http"):
        image_path = image_rel
    else:
        # The image path is relative to the pipeline's root directory.
        # Construct the full path and check if it exists.
        full_path = PIPELINE_ROOT / image_rel
        if full_path.exists():
            image_path = str(full_path)
        else:
            st.error(f"Could not find image file: {image_rel} (looked in {full_path})")
            image_path = ""

    # Prepare text
    paragraphs = scene.get("paragraphs", [])
    text = "\n\n".join(paragraphs)
    text = re.sub(r"^```.*?```", "", text, flags=re.S).strip()

    # Render layout
    pressed = render_scene_layout(
        image_url=image_path,
        text=text,
        speed=speed,
        max_width="60ch",
        buttons=buttons,
    )
    return pressed


def create_scene_page(scene_num: int, custom_nav: bool = False):
    def render_page():
        st.markdown(f"## Scene {scene_num}")
        st.divider()

        # Define buttons dynamically based on the current scene
        buttons = []
        if scene_num > 1:
            buttons.append({"label": "⬅️ Back", "key": f"btn_back_{scene_num}"})

        if scene_num < 3:
            buttons.append({"label": "Next Scene ➡️", "key": f"btn_next_{scene_num}"})
        else:  # On the last scene, the button navigates to the feedback page
            buttons.append({"label": "Finish & Rate Story ⭐", "key": "btn_finish_story"})

        pressed = display_scene(scene_num, buttons=buttons)

        if custom_nav and pressed:
            if pressed.get("⬅️ Back"):
                st.session_state.page_idx -= 1
                st.rerun()
            elif pressed.get("Next Scene ➡️") or pressed.get("Finish & Rate Story ⭐"):
                st.session_state.page_idx += 1
                st.rerun()
    return render_page
