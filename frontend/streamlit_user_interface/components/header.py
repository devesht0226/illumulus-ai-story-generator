# components/header.py

import streamlit as st
import database


def header():
    cols = st.columns([3, 1])
    with cols[0]:
        st.title("ILLUMULS Storytelling Studio")
    with cols[1]:
        st.metric("Stories Created", database.count_stories())
    st.markdown("---")
