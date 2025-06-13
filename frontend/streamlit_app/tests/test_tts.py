import pytest
from modules.clients.tts import create_tts_client, MockTTSClient, CoquiTTSClient

class DummyText:
    text = "Hello"

def test_create_mock_tts_client():
    client = create_tts_client('mock')
    assert isinstance(client, MockTTSClient)

def test_mock_tts_generate_returns_silence_audio():
    client = create_tts_client('mock')
    audio = client.generate(DummyText.text)
    # WAV header starts with 'RIFF'
    assert audio[:4] == b'RIFF'

def test_create_coqui_tts_client():
    client = create_tts_client('coqui')
    assert isinstance(client, CoquiTTSClient)

