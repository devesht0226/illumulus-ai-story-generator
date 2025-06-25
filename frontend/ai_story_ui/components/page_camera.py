import streamlit as st
from .layout import central_box

def render_page():
    def content():
        st.markdown("<div style='font-size: 3rem; text-align: center;'>📸</div>", unsafe_allow_html=True)
        st.image("https://cdn-icons-png.flaticon.com/512/747/747545.png", width=64)
        st.markdown("<div class='illumulus-field-heading'>Capture Your Character</div>", unsafe_allow_html=True)
        st.image("https://placehold.co/320x240?text=Camera+Feed", width=320)
        st.button("Take Snapshot", key="take_snapshot")
        st.markdown("<br>", unsafe_allow_html=True)
        st.text_input("Name", key="char_name")
        st.selectbox("Age Range", ["5–10", "11–15", "16–20", "21–30", "31+"], key="char_age")
        st.selectbox("Number of Persons in Photo", [1,2,3,4,5], key="char_num_persons")
        st.selectbox("Expression", ["Happy", "Curious", "Scared", "Angry", "Surprised"], key="char_expression")
        st.markdown("<br>", unsafe_allow_html=True)
        with st.container():
            st.markdown('<div class="green-btn">', unsafe_allow_html=True)
            if st.button("Next: Choose Genre", key="next_choose_genre"):
                st.session_state.page_idx = 2
                st.rerun()
            st.markdown('</div>', unsafe_allow_html=True)
    central_box(content) 