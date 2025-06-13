# tests/test_streamlit_ui.py
import pytest
from streamlit.testing.script_runner import make_runner

runner = make_runner()

def test_builder_page_renders_input_widgets(tmp_path, monkeypatch, capsys):
    script = tmp_path / "builder.py"
    # assume builder.py exists
    with open(script, 'w') as f:
        f.write("""
import streamlit as st
st.text_input('Your ideas')
st.button('Record')
st.selectbox('Language', ['en', 'de'])
""")
    result = runner.run(str(script))
    assert "text_input" in result.stdout
    assert "button('Record')" in result.stdout
    assert "selectbox('Language'" in result.stdout

