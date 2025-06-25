import streamlit as st

def central_box(content_func, *args, **kwargs):
    """
    Renders the main heading and all page content directly on the default Streamlit background. No white box.
    """
    st.markdown(
        """
        <style>
        .illumulus-heading {
            color: #18181b;
            font-size: 2.5rem;
            font-weight: bold;
            text-align: center;
            margin-bottom: 1.5rem;
            letter-spacing: 1px;
            text-shadow: 0 2px 8px rgba(0,0,0,0.08);
        }
        .illumulus-field-heading {
            color: #222;
            font-size: 1.5rem;
            font-weight: bold;
            text-align: center;
            margin-bottom: 1.2rem;
            letter-spacing: 0.5px;
            text-shadow: 0 1px 4px rgba(0,0,0,0.08);
        }
        .green-btn button {
            background-color: #22bb33 !important;
            color: #fff !important;
            font-weight: bold;
            border-radius: 8px !important;
            border: none !important;
            padding: 0.5rem 1.5rem !important;
            margin-top: 1rem;
            margin-bottom: 0.5rem;
            box-shadow: 0 2px 8px rgba(34,187,51,0.08);
            transition: background 0.2s;
        }
        .green-btn button:hover {
            background-color: #1e9c2f !important;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )
    st.markdown('<div class="illumulus-heading">Project Illumulus</div>', unsafe_allow_html=True)
    content_func(*args, **kwargs) 