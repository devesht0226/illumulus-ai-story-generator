# components/header.py

import streamlit as st
import database
from .style_utils import get_lego_separator_html

def header(): # No changes needed in this file
    cols = st.columns([3, 1])
    with cols[0]:
        st.title("ILLUMULS Storytelling Studio")
    with cols[1]:
        st.metric("Stories Created", database.count_stories())

    st.markdown(get_lego_separator_html(), unsafe_allow_html=True)
