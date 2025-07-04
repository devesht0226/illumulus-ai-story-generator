import sys
import os
import streamlit as st
import uuid

# Add project root to sys.path to allow imports from other directories
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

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
    ("Scene 2", create_scene_page(scene_num=2)),
    ("Scene 3", create_scene_page(scene_num=3)),
    ("Feedback", page_feedback.render_page),
]

# Pages that should NOT show navigation
NO_NAV_PAGES = {7}  # Feedback page

# Pages with custom Next/Back only (centered, green)
CUSTOM_NAV_PAGES = {0, 1, 2, 3, 4}  # Story Idea, Camera & Character, Genre, Confirm, Scene 1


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

            # Back Button (hide on pages 1, 2, 3)
            if st.session_state.page_idx > 0 and st.session_state.page_idx not in {1, 2, 3}:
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
