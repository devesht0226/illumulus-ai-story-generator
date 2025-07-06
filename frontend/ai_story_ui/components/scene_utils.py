import os
import re
import streamlit as st
from pathlib import Path
from only_agents.modules.utils.scene_loader import SceneManager

# The root of the entire project, to correctly locate the 'only_agents' output directory.
# The current file is at .../frontend/ai_story_ui/components/scene_utils.py
PROJECT_ROOT = Path(__file__).resolve().parents[3]
print(f"APP_ROOT in scene_utils : {APP_ROOT}")
# The directory where the story generation pipeline saves its output files.
OUTPUT_ROOT = PROJECT_ROOT / "only_agents"

# Constants for directory and file names
GENERATED_STORIES_DIR = "generated_stories"
STORY_FILENAME = "story.json"


def get_scene_manager(uuid: str) -> SceneManager | None:
    """
    Loads the SceneManager for a given UUID, with error handling for missing
    or corrupt files. Returns None if loading fails.
    """
    story_path = OUTPUT_ROOT / GENERATED_STORIES_DIR / uuid / STORY_FILENAME
    if not story_path.exists():
        st.error(f"Story file not found: {story_path}")
        return None
    try:
        return SceneManager(str(story_path))
    except Exception as e:
        st.error(f"Failed to load or parse story file: {e}")
        return None



def display_scene_content(scene_num: int):
    """Displays the image and text for a given scene in a two-column layout."""
    uuid = st.session_state.get("myuuid")
    if not uuid:
        st.error("No story session found. Please generate a story first.")
        return

    mgr = get_scene_manager(uuid)
    if not mgr or not (scene := mgr.get_scene(scene_num)):
        st.error(f"Scene {scene_num} not found.")
        return

    # Determine image URL or path
    image_rel = scene.get("image", "")
    image_path = None
    if image_rel.startswith("http"):
        image_path = image_rel
    else:
        # Image paths in the JSON are relative to the output root (e.g., "generated_stories/...").
        full_path = OUTPUT_ROOT / image_rel
        if full_path.exists():
            image_path = str(full_path)
        else:
            # Don't show an error, just have no image path for the placeholder.
            image_path = ""

    # Two-column layout for image and text
    col1, col2 = st.columns([2, 3])

    with col1:
        if image_path:
            st.image(image_path, use_column_width=True)
        else:
            # Placeholder for missing image
            st.markdown(
                """
                <div style="height: 300px; background-color: #fafafa; border: 1px dashed #ddd; display: flex; align-items: center; justify-content: center; border-radius: 10px;">
                    <span style="color: #aaa;">No image generated</span>
                </div>
                """,
                unsafe_allow_html=True,
            )

    with col2:
        # Prepare text
        paragraphs = scene.get("paragraphs", [])
        text = "\n\n".join(p.strip() for p in paragraphs)

        # If the entire text block is wrapped in markdown code fences, extract the content.
        # The original regex was buggy as it deleted the content instead of extracting it.
        match = re.match(r"^\s*```[a-z]*\s*\n?(.*?)\n?\s*```\s*$", text, re.DOTALL)
        if match:
            text = match.group(1).strip()

        # Custom styled text container for better readability and scrolling
        st.markdown(
            f"""
            <div style="height: 400px; overflow-y: auto; padding: 1rem; border: 1px solid #eee; border-radius: 10px; background-color: #fcfcfc; font-size: 1.1rem; line-height: 1.6;">
                {text}
            </div>
            """,
            unsafe_allow_html=True,
        )


def create_scene_page(scene_num: int, custom_nav: bool = False):
    def render_page():
        # Title and progress indicator
        st.markdown(f"## Scene {scene_num}")
        st.caption(f"Part {scene_num} of 3")
        st.divider()

        # Display image and text content in a two-column layout
        display_scene_content(scene_num)

        # Navigation buttons below the content, using columns for alignment
        st.write("")  # Spacer
        back_pressed, next_pressed = False, False
        nav_cols = st.columns([1, 1, 1])

        with nav_cols[0]:
            if scene_num > 1:
                if st.button("⬅️ Back", key=f"btn_back_{scene_num}", use_container_width=True):
                    back_pressed = True
        
        with nav_cols[2]:
            if scene_num < 3:
                if st.button("Next Scene ➡️", key=f"btn_next_{scene_num}", use_container_width=True):
                    next_pressed = True
            else:
                if st.button("Finish & Rate Story ⭐", key="btn_finish_story", use_container_width=True):
                    next_pressed = True

        if custom_nav:
            if back_pressed:
                st.session_state.page_idx -= 1
                st.rerun()
            elif next_pressed:
                st.session_state.page_idx += 1
                st.rerun()
    return render_page
