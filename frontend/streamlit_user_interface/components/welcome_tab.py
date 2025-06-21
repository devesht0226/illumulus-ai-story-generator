import streamlit as st
from pathlib import Path
from .style_utils import get_lego_separator_html

def render_welcome():
    """
    Renders the Welcome tab with instructions and thematic elements. # No changes needed in this file
    """

    # Check if a new session was just created to show a success message
    if "session_id" in st.session_state:
        st.success("Your new session is ready! Let's start building your story.")

    # --- Hero Section ---
    st.markdown('<div class="welcome-hero-container">', unsafe_allow_html=True)
    hero_image_path = Path("assets/images/lego_hero.png") # Assuming a new hero image
    if hero_image_path.is_file():
        # Use columns to center and reduce the image size
        col_left, col_center, col_right = st.columns([1, 2, 1]) # Adjust ratios to change image size
        with col_center:
            st.image(str(hero_image_path), use_container_width=True) # Image fills its column
    else:
        st.markdown('<div style="height: 150px; background-color: #F0F2F6; border-radius: 10px; display: flex; align-items: center; justify-content: center;"><h3>[Placeholder for Hero Image]</h3></div>', unsafe_allow_html=True)

    st.title("Welcome to the ILLUMULS Storytelling Studio!")
    st.markdown("##### Where your imagination builds worlds, one brick at a time.")
    st.markdown('</div>', unsafe_allow_html=True) # Close welcome-hero-container

    st.markdown(get_lego_separator_html(), unsafe_allow_html=True)

    # --- How to Get Started - Step-by-Step ---
    st.header("How to Get Started")
    st.markdown("Follow these simple steps to construct your first digital story:")

    # Define the steps
    steps = [
        {"icon": "🧱", "title": "Start Building", "text": "Click the **'Start Building'** button in the sidebar to begin a fresh creative session."},
        {"icon": "✍️", "title": "Define Your Elements", "text": "Navigate to the **'Builder'** tab to brainstorm characters, settings, plot, and style."},
        {"icon": "🎨", "title": "Create Scenes", "text": "In the **'Scene'** tab, generate vivid text, images, and narration for each part of your story."},
        {"icon": "💬", "title": "Review & Share", "text": "Visit the **'Feedback'** tab to review your complete story and provide suggestions."},
        {"icon": "⚙️", "title": "Customize", "text": "Explore the **'Settings'** tab to fine-tune AI models and other preferences for your studio."}
    ]

    # Render steps in a grid
    cols_per_row = 3 # Adjust as needed
    num_rows = (len(steps) + cols_per_row - 1) // cols_per_row

    for r in range(num_rows):
        cols = st.columns(cols_per_row)
        for c in range(cols_per_row):
            step_index = r * cols_per_row + c
            if step_index < len(steps):
                step = steps[step_index]
                with cols[c]:
                    st.markdown(f"""
                    <div class="lego-step-card">
                        <div class="lego-step-icon">{step['icon']}</div>
                        <h4>{step['title']}</h4>
                        <p>{step['text']}</p>
                    </div>
                    """, unsafe_allow_html=True)
    
    st.markdown(get_lego_separator_html(), unsafe_allow_html=True)
    st.info("Tip: Don't be afraid to experiment! The studio is designed to be your creative playground.")