import streamlit as st
from components import page_idea, page_camera, page_genre, page_confirm, page_scene1, page_scene2, page_scene3, page_feedback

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

# Pages that should NOT show the navigation bar
NO_NAV_PAGES = {7}  # Only Feedback page has no nav

# Pages that should show only Next/Back (centered, green)
CUSTOM_NAV_PAGES = {2, 3}  # Genre, Confirm

def main():
    st.set_page_config(page_title="AI Story Writing App", layout="centered", initial_sidebar_state="collapsed")
    if "page_idx" not in st.session_state:
        st.session_state.page_idx = 0
    page_name, page_func = PAGES[st.session_state.page_idx]
    page_func()
    # Navigation controls (centered, green, on all pages except feedback)
    if st.session_state.page_idx not in NO_NAV_PAGES:
        with st.container():
            st.markdown('<div class="green-btn" style="display: flex; justify-content: center; gap: 1.5rem;">', unsafe_allow_html=True)
            if st.session_state.page_idx > 0:
                if st.button("⬅️ Back", key="nav_back"):
                    st.session_state.page_idx -= 1
                    st.rerun()
            if st.session_state.page_idx < len(PAGES)-1 and st.session_state.page_idx not in CUSTOM_NAV_PAGES:
                if st.button("Next ➡️", key="nav_next"):
                    st.session_state.page_idx += 1
                    st.rerun()
            st.markdown('</div>', unsafe_allow_html=True)

if __name__ == "__main__":
    main() 