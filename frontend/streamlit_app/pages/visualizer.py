# File: pages/visualizer.py
import streamlit as st

def main():
    st.title("Image Visualizer")
    images = st.session_state.get('story_images', [])
    if not images:
        st.info("No images available yet.")
        return
    st.image(images, width=400)

if __name__ == '__main__':
    main()

