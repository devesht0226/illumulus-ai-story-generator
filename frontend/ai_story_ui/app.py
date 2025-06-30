import streamlit as st
from components import (
    page_idea, page_camera, page_genre, 
    page_confirm, page_scene1, page_scene2, 
    page_scene3, page_feedback
)

# List of pages with their render functions
PAGES = [
    ("Story Idea", page_idea.render_page),
    ("Camera & Character", page_camera.render_page),
    ("Genre", page_genre.render_page),
    ("Confirm", page_confirm.render_page),
    ("Scene 1", page_scene1.render_page),
    ("Scene 2", page_scene2.render_page),
    ("Scene 3", page_scene3.render_page),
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

    # Initialize page index if not in session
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
                    st._rerun()  # ✔️ Use _rerun() safely

            # Next Button (skip for CUSTOM_NAV_PAGES)
            if (st.session_state.page_idx < len(PAGES) - 1 and 
                st.session_state.page_idx not in CUSTOM_NAV_PAGES):
                if st.button("Next ➡️", key="nav_next"):
                    st.session_state.page_idx += 1
                    st._rerun()  # ✔️ Use _rerun()

            st.markdown('</div>', unsafe_allow_html=True)


if __name__ == "__main__":
    main()
