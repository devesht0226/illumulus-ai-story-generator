import pytest
from modules.clients.transcription import create_transcription_client, MockTranscriptionClient, WhisperTranscriptionClient

class DummyAudio:
    data = b"\x00\x01"

def test_create_mock_transcription_client():
    client = create_transcription_client('mock')
    assert isinstance(client, MockTranscriptionClient)

def test_mock_transcription_transcribe_returns_fixed_text():
    client = create_transcription_client('mock')
    text = client.transcribe(DummyAudio.data)
    assert isinstance(text, str)
    assert text == "hello world"

def test_create_real_transcription_client():
    client = create_transcription_client('whisper')
    assert isinstance(client, WhisperTranscriptionClient)
