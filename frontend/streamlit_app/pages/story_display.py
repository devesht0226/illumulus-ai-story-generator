# File: pages/story_display.py
import streamlit as st

def main():
    st.title("Story Display")
    # Retrieve story paragraphs and images
    paragraphs = st.session_state.get('story_paragraphs', [])
    images = st.session_state.get('story_images', [])

    if not paragraphs and not images:
        st.info("No story available. Start by building your story.")
        return

    # Display each paragraph
    for i, para in enumerate(paragraphs):
        st.markdown(f"**Part {i+1}:**")
        st.write(para)

    # Display image gallery
    if images:
        st.subheader("Illustrations")
        st.image(images, width=400)

if __name__ == '__main__':
    main()
