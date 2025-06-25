import streamlit as st
from .layout import central_box

def render_page():
    def content():
        st.markdown("<div style='font-size: 3rem; text-align: center;'>💡</div>", unsafe_allow_html=True)
        st.image("https://cdn-icons-png.flaticon.com/512/616/616490.png", width=64)
        st.markdown("<div class='illumulus-field-heading'>Begin Your Story Journey</div>", unsafe_allow_html=True)
        idea = st.text_area("Story Idea", placeholder="Enter your story idea…", key="story_idea", height=180, label_visibility="collapsed")
        st.markdown("<br>", unsafe_allow_html=True)
        disabled = not bool(idea.strip())
        with st.container():
            st.markdown('<div class="green-btn">', unsafe_allow_html=True)
            if st.button("Next: Capture You", disabled=disabled, key="next_capture_you"):
                st.session_state.page_idx = 1
                st.rerun()
            st.markdown('</div>', unsafe_allow_html=True)
    central_box(content) 