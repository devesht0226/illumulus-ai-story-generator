import sys
import os
import streamlit as st
import uuid
import asyncio

# Add project root to sys.path to allow imports from other directories.
# This must be done before attempting to import any project-specific modules.
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

# --- DEV MODE TOGGLE ---
# Set this to True to automatically generate a story on first load for faster testing.
# Set to False for the normal, multi-step user flow.
DEV_AUTO_START_GENERATION = False

# Conditionally import generation modules only when in dev mode
if DEV_AUTO_START_GENERATION:
    from config import STORY_GENERATION_DEFAULTS
    from only_agents.modules.pipeline.streamlit_pipeline_reflexion import run_stepwise_story_pipeline, StoryContext, StoryResult


from components import (
    page_idea, page_camera, page_genre, 
    page_confirm, page_feedback
)
from components.scene_utils import create_scene_page

# List of pages with their render functions
PAGES = [
    ("Story Idea", page_idea.render_page),
    ("Camera & Character", page_camera.render_page),
    ("Genre", page_genre.render_page),
    ("Confirm", page_confirm.render_page),
    ("Scene 1", create_scene_page(scene_num=1, custom_nav=True)),
    ("Scene 2", create_scene_page(scene_num=2, custom_nav=True)),
    ("Scene 3", create_scene_page(scene_num=3, custom_nav=True)),
    ("Feedback", page_feedback.render_page),
]

# Pages that should NOT show navigation
NO_NAV_PAGES = {7}  # Feedback page

# Pages with custom Next/Back only (centered, green)
CUSTOM_NAV_PAGES = {0, 1, 2, 3, 4, 5, 6}  # All pages before feedback now have custom nav


def main():
    st.set_page_config(
        page_title="AI Story Writing App",
        layout="centered",
        initial_sidebar_state="collapsed"
    )

    # Initialize session state for uuid and page index if they don't exist
    if 'myuuid' not in st.session_state:
        st.session_state.myuuid = str(uuid.uuid4())
    if "page_idx" not in st.session_state:
        st.session_state.page_idx = 0

    # --- DEV MODE: AUTO-GENERATE STORY ---
    # If dev mode is on and we haven't started generation yet, do it automatically.
    # This block can be safely removed later by setting the flag above to False.
    if DEV_AUTO_START_GENERATION and 'story_generation_started' not in st.session_state:
        with st.spinner("DEV MODE: Auto-generating story... This may take a moment."):
            session_uuid = st.session_state.myuuid
            story_inputs = {
                "idea": "A curious robot who discovers a hidden garden on Mars.",
                "genre": "Sci-Fi",
                "age": "11–15",
                "emotion": "Curious",
                "name": "Rover"
            }

            story_ctx = StoryContext(
                uuid=session_uuid,
                idea=story_inputs["idea"],
                genre=story_inputs["genre"],
                tone=story_inputs["emotion"],
                audience=story_inputs["age"],
                uploaded_background=None,
                uploaded_personas=None,
                human_feedback_text="",
                **STORY_GENERATION_DEFAULTS
            )

            try:
                result: StoryResult = asyncio.run(run_stepwise_story_pipeline(story_ctx))
                if result.error:
                    st.error(f"DEV MODE: Auto-generation failed: {result.error}")
                    st.session_state['story_generation_started'] = 'failed'
                else:
                    st.session_state['story_generation_started'] = True
                    st.session_state.page_idx = 4  # Index for "Scene 1"
                    st.rerun()
            except Exception as e:
                st.error(f"DEV MODE: An exception occurred during auto-generation: {e}")
                st.session_state['story_generation_started'] = 'failed'


    # Render current page
    page_name, page_func = PAGES[st.session_state.page_idx]
    page_func()

    # Navigation controls
    if st.session_state.page_idx not in NO_NAV_PAGES:
        with st.container():
            st.markdown(
                '<div class="green-btn" style="display: flex; justify-content: center; gap: 1.5rem;">',
                unsafe_allow_html=True
            )

            # Back Button (hide on pages with custom navigation)
            if st.session_state.page_idx > 0 and st.session_state.page_idx not in CUSTOM_NAV_PAGES:
                if st.button("⬅️ Back", key="nav_back"):
                    st.session_state.page_idx -= 1
                    st.rerun()

            # Next Button (skip for CUSTOM_NAV_PAGES)
            if (st.session_state.page_idx < len(PAGES) - 1 and 
                st.session_state.page_idx not in CUSTOM_NAV_PAGES):
                if st.button("Next ➡️", key="nav_next"):
                    st.session_state.page_idx += 1
                    st.rerun()

            st.markdown('</div>', unsafe_allow_html=True)


if __name__ == "__main__":
    main()
