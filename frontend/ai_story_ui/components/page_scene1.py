import streamlit as st
from .layout import central_box
import os
import json

def render_page():
    def content():
        st.markdown("<div style='font-size: 3rem; text-align: center;'>🖼️</div>", unsafe_allow_html=True)
        st.markdown("<div class='illumulus-field-heading'>Scene 1</div>", unsafe_allow_html=True)

        # Load the first paragraph from final_story.json, skipping <story> tag
        story_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../../only_agents/final_story.json'))
        first_paragraph = "[Story not found]"
        if os.path.exists(story_path):
            with open(story_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
                story = data.get('story', '')
                # Remove <story> tag if present
                story = story.lstrip('<story>').lstrip().replace('\r', '')
                paragraphs = [p.strip() for p in story.split('\n\n') if p.strip()]
                # Remove any paragraph that is just <story> or empty
                paragraphs = [p for p in paragraphs if p.lower() != '<story>' and p]
                if paragraphs:
                    first_paragraph = paragraphs[0]

        # Find the latest story image (story_image/story_*_webis_image_1.png)
        image_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../../only_agents/story_image'))
        image_path = None
        if os.path.isdir(image_dir):
            images = [f for f in os.listdir(image_dir) if f.endswith('_webis_image_1.png')]
            if images:
                # Use the image with the highest story number
                images.sort(reverse=True)
                image_path = os.path.join(image_dir, images[0])
        if image_path and os.path.exists(image_path):
            st.image(image_path, width=320)
        else:
            st.image("https://placehold.co/320x180?text=Scene+1+Image", width=320)

        st.markdown(f"**Scene 1 Narrative:**\n{first_paragraph}")
        st.button("Play Narration", key="play_scene1")
        with st.container():
            st.markdown('<div class="green-btn">', unsafe_allow_html=True)
            if st.button("Next: Scene 2", key="next_scene2"):
                st.session_state.page_idx = 5
                st.rerun()
            st.markdown('</div>', unsafe_allow_html=True)
    central_box(content)