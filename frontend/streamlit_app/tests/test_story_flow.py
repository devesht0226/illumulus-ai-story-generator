# tests/test_story_flow.py
import pytest
from modules.story.manager import StoryManager
from modules.clients.llm import MockLLMClient
from modules.clients.image import MockImageClient
from modules.clients.tts import MockTTSClient

@pytest.fixture
def story_mgr():
    llm = MockLLMClient()
    img = MockImageClient()
    tts = MockTTSClient()
    return StoryManager(transcriber=None, llm_client=llm, image_client=img, tts_client=tts)

def test_story_manager_initial_state(story_mgr):
    assert story_mgr.history == []
    assert story_mgr.metadata == {}
