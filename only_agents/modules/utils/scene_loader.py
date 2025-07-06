import json
import time
import re
from typing import Generator, Optional, List, Dict
import os

# Make sure this matches your pipeline’s OUTPUT_DIR
PIPELINE_OUTPUT = os.path.abspath(
    os.path.join(os.path.dirname(__file__), os.pardir, os.pardir, "only_agents", "only_agents")
)
DEFAULT_FINAL = os.path.join(
    PIPELINE_OUTPUT,
    "final_story.json"
)

class SceneManager:
    def __init__(self, story_path: str = DEFAULT_FINAL):
        # If a bare UUID was passed, build the per-user path
        if not story_path.endswith('.json') or os.path.basename(story_path).count('.') == 0:
            project_root = os.path.abspath(
                os.path.join(os.path.dirname(__file__), os.pardir, os.pardir, os.pardir)
            )
            story_path = os.path.join(
                project_root,
                "only_agents",
                f"final_story_{story_path}.json"
            )
        print(f"[SceneManager] Initializing with story_path={story_path}")
        self.story_path = story_path
        self.story = self._load_story()

    def _load_story(self) -> Dict:
        print(f"[SceneManager] Loading story from {self.story_path}")
        try:
            with open(self.story_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            print(f"[SceneManager] Successfully read JSON keys: {list(data.keys())}")
            return data
        except FileNotFoundError:
            print(f"[SceneManager] FileNotFoundError – {self.story_path} does not exist")
            return {}
        except json.JSONDecodeError as e:
            print(f"[SceneManager] JSONDecodeError – {e}")
            return {}

    def get_scenes(self) -> List[Dict]:
        """
        Returns the list of scene objects from the story JSON.
        Each scene dict should include id, title, image, paragraphs, metadata.
        """
        return self.story.get("scenes", [])

    def get_scene(self, scene_num: int) -> Optional[Dict]:
        """
        Returns the scene dict matching the given id, or None if not found.
        """
        for scene in self.get_scenes():
            if scene.get("id") == scene_num:
                return scene
        print(f"[SceneManager] Scene {scene_num} not found in scenes array")
        return None

    def artificial_streaming(self, scene_num: int, rate: float = 0.05) -> Generator[str, None, None]:
        """
        Streams full scene text (joined paragraphs) one character at a time.
        """
        scene = self.get_scene(scene_num)
        if not scene:
            yield "[Scene not available]"
            return
        text = "\n\n".join(scene.get("paragraphs", []))
        buf = ""
        for ch in text:
            buf += ch
            yield buf
            time.sleep(rate)

    def artificial_streaming_by_word(self, scene_num: int, rate: float = 0.15) -> Generator[str, None, None]:
        """
        Streams full scene text one word (plus trailing whitespace) at a time.
        """
        scene = self.get_scene(scene_num)
        if not scene:
            yield "[Scene not available]"
            return
        text = "\n\n".join(scene.get("paragraphs", []))
        tokens = re.findall(r"\S+\s*", text)
        buf = ""
        for token in tokens:
            buf += token
            yield buf
            time.sleep(rate)
