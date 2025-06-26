import streamlit as st
from .layout import central_box
import os
import json

def render_page():
    def content():
        st.markdown("<div style='font-size: 3rem; text-align: center;'>🖼️</div>", unsafe_allow_html=True)
        st.markdown("<div class='illumulus-field-heading'>Scene 2</div>", unsafe_allow_html=True)

        # Load the second paragraph from final_story.json
        story_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../../only_agents/final_story.json'))
        second_paragraph = "[Story not found]"
        if os.path.exists(story_path):
            with open(story_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
                story = data.get('story', '')
                paragraphs = [p.strip() for p in story.split('\n\n') if p.strip()]
                if not paragraphs:
                    paragraphs = [p.strip() for p in story.split('.') if p.strip()]
                if len(paragraphs) > 1:
                    second_paragraph = paragraphs[1]
                elif paragraphs:
                    second_paragraph = paragraphs[0]

        # Find the latest story image for scene 2 (story_image/story_*_webis_image_2.png)
        image_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../../only_agents/story_image'))
        image_path = None
        if os.path.isdir(image_dir):
            images = [f for f in os.listdir(image_dir) if f.endswith('_webis_image_2.png')]
            if images:
                images.sort(reverse=True)
                image_path = os.path.join(image_dir, images[0])
        if image_path and os.path.exists(image_path):
            st.image(image_path, width=320)
        else:
            st.image("https://placehold.co/320x180?text=Scene+2+Image", width=320)

        st.markdown(f"**Scene 2 Narrative:**\n{second_paragraph}")
        st.button("Play Narration", key="play_scene2")
        with st.container():
            st.markdown('<div class="green-btn">', unsafe_allow_html=True)
            if st.button("Next: Scene 3", key="next_scene3"):
                st.session_state.page_idx = 6
                st.rerun()
            st.markdown('</div>', unsafe_allow_html=True)
    central_box(content)