import os
import re
import streamlit as st
from pathlib import Path
from PIL import Image
from only_agents.modules.utils.scene_loader import SceneManager
from .layout import central_box

# The root of the entire project, to correctly locate the 'only_agents' output directory.
# The current file is at .../frontend/ai_story_ui/components/scene_utils.py
PROJECT_ROOT = Path(__file__).resolve().parents[3]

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
    session_uuid = st.session_state.get("myuuid")
    if not session_uuid:
        st.error("No story session found. Please generate a story first.")
        return

    mgr = get_scene_manager(session_uuid)
    if not mgr or not (scene := mgr.get_scene(scene_num)):
        st.error(f"Scene {scene_num} not found.")
        return

    # Determine image URL or path
    image_rel = scene.get("image", "")
    image_path = None
    image_obj = None
    if image_rel.startswith("http"):
        image_path = image_rel
    else:
        # Image paths in the JSON are relative to the output root (e.g., "generated_stories/...").
        full_path = OUTPUT_ROOT / str(image_rel).replace("\\", "/")
        if full_path.exists():
            image_path = str(full_path.resolve())
            try:
                image_obj = Image.open(image_path)
            except Exception:
                image_obj = None
        else:
            # Don't show an error, just have no image path for the placeholder.
            image_path = ""

    # Two-column layout for image and text
    col1, col2 = st.columns([2, 3])

    with col1:
        if image_obj is not None:
            st.image(image_obj, use_column_width=True)
        elif image_path and image_path.startswith("http"):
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
        cleaned_paragraphs = []
        seen = set()
        for p in paragraphs:
            p_norm = re.sub(r"\s+", " ", p.strip())
            if p_norm and p_norm not in seen:
                cleaned_paragraphs.append(p.strip())
                seen.add(p_norm)

        if not cleaned_paragraphs:
            cleaned_paragraphs = ["Story text unavailable for this scene."]
        text = "\n\n".join(cleaned_paragraphs)

        # If the entire text block is wrapped in markdown code fences, extract the content.
        # The original regex was buggy as it deleted the content instead of extracting it.
        match = re.match(r"^\s*```[a-z]*\s*\n?(.*?)\n?\s*```\s*$", text, re.DOTALL)
        if match:
            text = match.group(1).strip()

        # Display text directly on the page, removing the fixed-height scrolling div.
        # This allows the page to scroll naturally for better readability.
        st.markdown(
            f"<div class='story-text'>{text}</div>",
            unsafe_allow_html=True,
        )


def create_scene_page(scene_num: int, custom_nav: bool = False):
    def render_page():
        # This inner function defines the page content.
        def page_content():
            # Title and progress indicator
            st.markdown(f"## Scene {scene_num}")
            st.caption(f"Part {scene_num} of 3")
            st.divider()

            # Display image and text content in a two-column layout
            display_scene_content(scene_num)

            # Navigation buttons with improved styling and layout
            st.write("") # Spacer
            st.divider()
            back_pressed, next_pressed = False, False
            nav_cols = st.columns([1, 4, 1]) # Use unequal columns to push buttons to the sides

            with nav_cols[0]:
                if scene_num > 1:
                    st.markdown('<div class="nav-button-secondary">', unsafe_allow_html=True)
                    if st.button("⬅️ Back", key=f"btn_back_{scene_num}"):
                        back_pressed = True
                    st.markdown('</div>', unsafe_allow_html=True)
            
            with nav_cols[2]:
                st.markdown('<div class="nav-button-primary">', unsafe_allow_html=True)
                if scene_num < 3:
                    if st.button("Next Scene ➡️", key=f"btn_next_{scene_num}"):
                        next_pressed = True
                else:
                    if st.button("Finish & Rate Story ⭐", key="btn_finish_story"):
                        next_pressed = True
                st.markdown('</div>', unsafe_allow_html=True)

            if custom_nav:
                if back_pressed:
                    st.session_state.page_idx -= 1
                    getattr(st, "rerun", st.experimental_rerun)()
                elif next_pressed:
                    st.session_state.page_idx += 1
                    getattr(st, "rerun", st.experimental_rerun)()

        # Wrap the page content in the central_box layout for consistent styling
        central_box(page_content)

    return render_page
