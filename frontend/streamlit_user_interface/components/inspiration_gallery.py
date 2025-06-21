# components/inspiration_gallery.py
import streamlit as st
from pathlib import Path
from utils.ui_helpers import _encode_image # Use the existing helper

# Define the images to be displayed in the gallery
GALLERY_IMAGES = [ # No changes needed in this file
    "assets/gallery/castle.png",
    "assets/gallery/forest.png",
    "assets/gallery/spaceship.png",
    "assets/gallery/city.png",
    "assets/gallery/dragon.png",
    "assets/gallery/knight.png",
    "assets/gallery/robot.png",
    "assets/gallery/wizard.png",
]

def render_inspiration_gallery():
    """
    Renders a static gallery of inspirational Lego-themed images.
    """
    st.markdown('<div class="inspiration-gallery-container">', unsafe_allow_html=True)
    st.subheader("🖼️ Inspiration Gallery")
    st.markdown("Spark your creativity with these scenes!")

    available_images = [img for img in GALLERY_IMAGES if Path(img).is_file()]

    if not available_images:
        st.info("Add images to the `assets/gallery/` folder to see them here. (e.g., castle.png, spaceship.png)")
    else:
        cols = st.columns(4)
        for i, img_path in enumerate(available_images):
            with cols[i % 4]:
                encoded_image = _encode_image(img_path)
                st.markdown(
                    f'<div class="gallery-item"><img src="{encoded_image}" alt="Inspiration Image"></div>',
                    unsafe_allow_html=True
                )
    st.markdown('</div>', unsafe_allow_html=True)