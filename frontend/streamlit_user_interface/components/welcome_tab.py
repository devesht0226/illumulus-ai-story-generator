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

    st.title("Welcome to the ILLUMULS Storytelling Studio!")
    st.markdown("##### Where your imagination builds worlds, one brick at a time.")

    st.markdown(get_lego_separator_html(), unsafe_allow_html=True)

    col1, col2 = st.columns([1, 2], gap="large")

    with col1:
        # Display a thematic image. Make sure this file exists.
        image_path = Path("assets/images/lego_welcome.png")
        if image_path.is_file():
            st.image(str(image_path), caption="Let's build a story!")
        else:
            st.info("Add a welcome image to `assets/images/lego_welcome.png` to display it here.")

    with col2:
        st.header("How to Get Started")
        st.markdown(
            """
            This studio is your creative partner for bringing stories to life. Here's how to begin:

            1.  **Start a New Session**: Click the **🧱 Start Building** button in the sidebar to create a fresh canvas for your new story.
            2.  **Go to the Builder**: Navigate to the **🧱 Builder** tab. This is where you'll brainstorm and define the core elements of your story.
            3.  **Create a Scene**: In the **🎨 Scene** tab, you'll use your elements to generate vivid descriptions, images, and narration for individual scenes.
            """
        )
        st.info("Tip: Use the **⚙️ Settings** tab to customize your AI models and other preferences.")