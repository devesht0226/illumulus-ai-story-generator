# tts_client.py
import torch
from typing import Optional
from TTS.api import TTS

class CoquiTTSClient:
    """ # No changes needed in this file
    Client for text-to-speech using the Coqui TTS library.
    """
    def __init__(self, model_name: str = "tts_models/multilingual/multi-dataset/xtts_v2"):
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.tts = TTS(model_name).to(self.device)

    def list_models(self) -> list:
        """
        Return a list of available TTS model identifiers.
        """
        return TTS.list_models()

    def list_speakers(self) -> list:
        """
        Return a list of available speakers for the current model.
        """
        return self.tts.speakers

    def synthesize_to_file(
        self,
        text: str,
        speaker: Optional[str] = None,
        language: Optional[str] = None,
        file_path: str = "output.wav",
    ) -> str:
        """
        Synthesize speech for the given text and save to a file.

        Returns the path to the generated audio file.
        """
        self.tts.tts_to_file(
            text=text,
            speaker=speaker,
            language=language,
            file_path=file_path,
        )
        return file_path
