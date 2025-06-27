import streamlit as st
from .layout import central_box

def render_page():
    def content():
        st.markdown("<div style='font-size: 3rem; text-align: center;'>✅</div>", unsafe_allow_html=True)
        st.image("https://cdn-icons-png.flaticon.com/512/190/190411.png", width=64)
        st.markdown("<div class='illumulus-field-heading'>Confirm Your Details</div>", unsafe_allow_html=True)
        st.markdown("""
        <div style='display: flex; flex-direction: column; align-items: center;'>
            <img src='https://placehold.co/120x90?text=Snapshot' style='border-radius: 8px; margin-bottom: 12px;'>
            <div style='background: #f8f8f8; border-radius: 12px; padding: 16px 24px; min-width: 320px; box-shadow: 0 2px 8px rgba(0,0,0,0.07);'>
                <b>Name:</b> Shravan <a href='#' style='float:right;'>Edit</a><br>
                <b>Age Range:</b> 11–15 <a href='#' style='float:right;'>Edit</a><br>
                <b>Persons:</b> 1 <a href='#' style='float:right;'>Edit</a><br>
                <b>Expression:</b> Happy <a href='#' style='float:right;'>Edit</a><br>
                <b>Genre:</b> Fantasy <a href='#' style='float:right;'>Edit</a>
            </div>
        </div>
        <br>
        """, unsafe_allow_html=True)
        with st.container():
            st.markdown('<div class="green-btn" style="display: flex; justify-content: center;">', unsafe_allow_html=True)
            if st.button("Generate Story", key="generate_story"):
                st.session_state.page_idx = 4
                st.rerun()
            st.markdown('</div>', unsafe_allow_html=True)
    central_box(content) 