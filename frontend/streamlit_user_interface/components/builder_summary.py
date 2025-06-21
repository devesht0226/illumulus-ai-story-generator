# components/builder_summary.py
import streamlit as st

def render_builder_summary():
    """
    Renders a summary of the story's core elements in a compact, sticky panel. # No changes needed in this file
    """
    st.markdown('<div class="builder-summary-container">', unsafe_allow_html=True)
    st.subheader("📖 Story Blueprint")
    st.markdown("_A quick reference for your story's core elements._")

    elements = st.session_state.get("builder_elements", {})
    
    def display_element(title, content_key, icon):
        content = elements.get(content_key, "")
        with st.expander(f"{icon} {title}", expanded=False):
            if content:
                st.markdown(content)
            else:
                st.markdown("_Not defined yet._")

    display_element("Characters", "characters", "👤")
    display_element("Setting", "setting", "🏞️")
    display_element("Plot", "plot", "📜")
    display_element("Style", "style", "✍️")
    
    st.markdown('</div>', unsafe_allow_html=True)