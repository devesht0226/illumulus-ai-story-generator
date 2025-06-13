# File: pages/builder.py
import streamlit as st

def main():
    st.title("Story Builder")
    # Text input for user ideas
    user_idea = st.text_input("Your ideas", key="user_idea")
    # Record button for voice input (placeholder)
    if st.button("Record Voice", key="record_button"):
        st.info("Voice recording not implemented yet.")
    # Language selector
    language = st.selectbox("Language", ["en", "de", "fr"], key="language")
    # Store in session state
    st.session_state.setdefault('user_idea', user_idea)
    st.session_state.setdefault('language', language)

if __name__ == '__main__':
    main()

