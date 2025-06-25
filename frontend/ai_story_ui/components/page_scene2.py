import streamlit as st
from .layout import central_box

def render_page():
    def content():
        st.markdown("<div style='font-size: 3rem; text-align: center;'>🖼️</div>", unsafe_allow_html=True)
        st.image("https://cdn-icons-png.flaticon.com/512/182/182292.png", width=64)
        st.markdown("<div class='illumulus-field-heading'>Scene 2</div>", unsafe_allow_html=True)
        st.image("https://placehold.co/320x180?text=Scene+2+Image", width=320)
        st.markdown("**Scene 2 Narrative:**\nSed do eiusmod tempor incididunt ut labore et dolore magna aliqua.")
        st.button("Play Narration", key="play_scene2")
        with st.container():
            st.markdown('<div class="green-btn">', unsafe_allow_html=True)
            if st.button("Next: Scene 3", key="next_scene3"):
                st.session_state.page_idx = 6
                st.rerun()
            st.markdown('</div>', unsafe_allow_html=True)
    central_box(content) 