import streamlit as st
from .layout import central_box
import os
import json

def render_page():
    def content():
        st.markdown("<div style='font-size: 3rem; text-align: center;'>🖼️</div>", unsafe_allow_html=True)
        st.markdown("<div class='illumulus-field-heading'>Scene 3</div>", unsafe_allow_html=True)

        # Load the third paragraph from final_story.json
        story_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../../only_agents/final_story.json'))
        third_paragraph = "[Story not found]"
        if os.path.exists(story_path):
            with open(story_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
                story = data.get('story', '')
                paragraphs = [p.strip() for p in story.split('\n\n') if p.strip()]
                if not paragraphs:
                    paragraphs = [p.strip() for p in story.split('.') if p.strip()]
                if len(paragraphs) > 2:
                    third_paragraph = paragraphs[2]
                elif len(paragraphs) > 0:
                    third_paragraph = paragraphs[-1]

        # Find the latest story image for scene 3 (story_image/story_*_webis_image_3.png)
        image_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../../only_agents/story_image'))
        image_path = None
        if os.path.isdir(image_dir):
            images = [f for f in os.listdir(image_dir) if f.endswith('_webis_image_3.png')]
            if images:
                images.sort(reverse=True)
                image_path = os.path.join(image_dir, images[0])
        if image_path and os.path.exists(image_path):
            st.image(image_path, width=320)
        else:
            st.image("https://placehold.co/320x180?text=Scene+3+Image", width=320)

        st.markdown(f"**Scene 3 Narrative:**\n{third_paragraph}")
        st.button("Play Narration", key="play_scene3")
        with st.container():
            st.markdown('<div class="green-btn">', unsafe_allow_html=True)
            if st.button("Give Feedback", key="give_feedback"):
                st.session_state.page_idx = 7
                st.rerun()
            st.markdown('</div>', unsafe_allow_html=True)
    central_box(content)