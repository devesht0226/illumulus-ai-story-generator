
# File: pages/generator.py
import streamlit as st

def main():
    st.title("Text Generator")
    segment = st.session_state.get('current_segment', '')
    st.markdown(segment)

if __name__ == '__main__':
    main()
