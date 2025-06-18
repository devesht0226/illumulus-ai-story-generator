import streamlit as st

def render_welcome():
    st.title("Welcome to the ILLUMULS Storytelling Studio!")
    st.subheader("Your AI-Powered Partner for Crafting Immersive Narratives")

    st.markdown("""
    Unleash your creativity and embark on a journey of digital storytelling. With ILLUMULS, you can:

    * 💡 **Spark Ideas**
    * 🎨 **Visualize Worlds**
    * 🗣️ **Hear Your Story**
    * 🔄 **Evolve Plots**
    """)

    if not st.session_state.get("session_id"):
        st.info("👇 **Click 'New Session' in the sidebar to begin!**")
    else:
        st.success(f"You're ready! Session: {st.session_state.session_id[:8]}...")

    st.markdown("---")
    st.markdown("### How It Works:")
    st.markdown("""
    1. **Start a Session**
    2. **Build Your Foundation**
    3. **Expand Your Narrative**
    4. **Add Voice**
    5. **Refine and Iterate**
    6. **Customize**
    """)