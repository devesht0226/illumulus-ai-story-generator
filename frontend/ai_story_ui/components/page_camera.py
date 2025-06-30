import streamlit as st
from PIL import Image
import requests
import io


def render_page():
    st.title("📸 Capture Your Character")

    # ✅ Initialize session state with correct types
    if "char_name" not in st.session_state:
        st.session_state["char_name"] = ""

    if "char_age" not in st.session_state:
        st.session_state["char_age"] = "Not set"

    if "char_expression" not in st.session_state:
        st.session_state["char_expression"] = "Not set"

    if "char_num_persons" not in st.session_state:
        st.session_state["char_num_persons"] = 1

    # 📝 Name input (manual)
    st.text_input("Name", key="char_name", placeholder="Enter character name")

    # 🎥 Webcam capture
    captured_image = st.camera_input("Capture Image")

    if captured_image:
        st.image(captured_image, caption="Captured Image")

        image = Image.open(captured_image)
        buffered = io.BytesIO()
        image.save(buffered, format="JPEG")
        buffered.seek(0)

        files = {'file': ('captured.jpg', buffered, 'image/jpeg')}
        api_url = "http://localhost:8000/analyze"  # Or Docker IP if different

        with st.spinner("Analyzing..."):
            try:
                response = requests.post(api_url, files=files)
                response.raise_for_status()
                result = response.json()

                st.success(f"✅ Detected {result['num_people']} person(s)")

                # 🔍 Show info for all detected persons
                if result["results"]:
                    for idx, face in enumerate(result["results"]):
                        st.subheader(f"🧠 Person {idx + 1}")
                        st.write(f"**Age Range:** {face['age_range']}")
                        st.write(f"**Emotion:** {face['emotion'].capitalize()}")
                        st.write(f"**Confidence:** {face.get('confidence', 'N/A')}")
                        st.markdown("---")

                    # ✅ Update session with the first person for story progression
                    first_face = result["results"][0]
                    st.session_state["char_age"] = first_face["age_range"]
                    st.session_state["char_expression"] = first_face["emotion"].capitalize()
                    st.session_state["char_num_persons"] = result["num_people"]

                else:
                    st.warning("⚠️ No face detected.")
                    st.session_state["char_age"] = "Unknown"
                    st.session_state["char_expression"] = "Neutral"
                    st.session_state["char_num_persons"] = 1

            except Exception as e:
                st.error(f"API Error: {e}")
                st.session_state["char_age"] = "Unknown"
                st.session_state["char_expression"] = "Neutral"
                st.session_state["char_num_persons"] = 1

    st.markdown("---")
    st.subheader("📝 Current Character Info (First Person Used)")
    st.write(f"**Name:** {st.session_state.get('char_name', 'Not set')}")
    st.write(f"**Age Range:** {st.session_state.get('char_age', 'Not set')}")
    st.write(f"**Emotion:** {st.session_state.get('char_expression', 'Not set')}")
    st.write(f"**Number of Persons:** {st.session_state.get('char_num_persons', 'Not set')}")

    # Centered Next button (no Back button)
    st.markdown('<div style="display: flex; justify-content: center; align-items: center; margin-top: 2rem;">', unsafe_allow_html=True)
    if st.button("Next ➡️", key="camera_next", use_container_width=False):
        st.session_state.page_idx = 2  # Genre page
        st.rerun()
    st.markdown('</div>', unsafe_allow_html=True)
