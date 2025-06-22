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
    col1, col2 = st.columns([1.5, 1], gap="large")
    with col1:
        st.title("Welcome to the ILLUMULS Storytelling Studio!")
        st.subheader("##### Where your imagination builds worlds, one brick at a time.")
        st.subheader("Ready to create? Click the **'Start Building'** button in the sidebar to begin a new session and unlock the builder's workshop. Follow the steps below to bring your story to life!")
        lego_story_tile = Path("assets/images/lego_story_tile.png")
        st.image(str(lego_story_tile), width=1200)
    with col2:
        hero_image_path = Path("assets/images/lego_hero.gif")
        if hero_image_path.is_file():
            st.image(str(hero_image_path), use_container_width=True)
        else:
            st.markdown('<div style="height: 100%; min-height: 200px; background-color: #E0E0E0; border-radius: 10px; display: flex; align-items: center; justify-content: center; color: #888;"><h3>[Hero Image]</h3></div>', unsafe_allow_html=True)

    st.markdown('</div>', unsafe_allow_html=True) # Close welcome-hero-container

    st.markdown(get_lego_separator_html(), unsafe_allow_html=True)

    # --- How to Get Started - Step-by-Step ---
    st.header("How to Get Started")
    st.markdown("Follow these simple steps to construct your first digital story:")

    # Define the steps
    steps = [
        {"icon": "🧱", "title": "Start Building", "text": "Click **'Start Building'** in the sidebar to begin a fresh creative session.", "color": "red"},
        {"icon": "✍️", "title": "Define Elements", "text": "Go to the **'Builder'** tab to define your characters, setting, and plot.", "color": "blue"},
        {"icon": "🎨", "title": "Create Scenes", "text": "Use the **'Scene'** tab to generate text, images, and narration for your story.", "color": "green"},
        {"icon": "💬", "title": "Review & Share", "text": "Visit the **'Feedback'** tab to review your story and provide suggestions.", "color": "yellow"},
        {"icon": "⚙️", "title": "Customize", "text": "Explore the **'Settings'** tab to fine-tune AI models and themes.", "color": "gray"}
    ]

    # Render steps in a grid
    cols = st.columns(len(steps))
    for i, step in enumerate(steps):
        with cols[i]:
            st.markdown(f"""
            <div class="lego-step-card lego-step-card-{step['color']}">
                <div class="lego-step-icon">{step['icon']}</div>
                <h4>{step['title']}</h4>
                <p>{step['text']}</p>
            </div>
            """, unsafe_allow_html=True)
    
    st.markdown(get_lego_separator_html(), unsafe_allow_html=True)
    st.info("Tip: Don't be afraid to experiment! The studio is designed to be your creative playground.")