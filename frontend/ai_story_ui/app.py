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

def main():
    st.set_page_config(page_title="AI Story Writing App", layout="centered", initial_sidebar_state="collapsed")
    if "page_idx" not in st.session_state:
        st.session_state.page_idx = 0
    page_name, page_func = PAGES[st.session_state.page_idx]
    page_func()
    # Navigation controls (for demo, not shown on last page)
    nav_col1, nav_col2 = st.columns([1,1])
    with nav_col1:
        if st.session_state.page_idx > 0:
            if st.button("⬅️ Back", key="nav_back"):
                st.session_state.page_idx -= 1
                st.rerun()
    with nav_col2:
        if st.session_state.page_idx < len(PAGES)-1:
            if st.button("Next ➡️", key="nav_next"):
                st.session_state.page_idx += 1
                st.rerun()

if __name__ == "__main__":
    main() 