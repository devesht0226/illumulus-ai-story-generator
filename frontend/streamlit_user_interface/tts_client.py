# tts_client.py
import torch
from typing import Optional

try:
    from TTS.api import TTS
    TTS_AVAILABLE = True
except ImportError:
    TTS_AVAILABLE = False
    print("Warning: TTS module not available. Text-to-speech functionality will be disabled.")

class CoquiTTSClient:
    """ # No changes needed in this file
    Client for text-to-speech using the Coqui TTS library.
    """
    def __init__(self, model_name: str = "tts_models/multilingual/multi-dataset/xtts_v2"):
        if not TTS_AVAILABLE:
            raise ImportError("TTS module not available. Please install coqui-tts for text-to-speech functionality.")
        
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.tts = TTS(model_name).to(self.device)

    def list_models(self) -> list:
        """
        Return a list of available TTS model identifiers.
        """
        if not TTS_AVAILABLE:
            return []
        return TTS.list_models()

    def list_speakers(self) -> list:
        """
        Return a list of available speakers for the current model.
        """
        if not TTS_AVAILABLE:
            return []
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
        if not TTS_AVAILABLE:
            raise ImportError("TTS module not available. Please install coqui-tts for text-to-speech functionality.")
        
        self.tts.tts_to_file(
            text=text,
            speaker=speaker,
            language=language,
            file_path=file_path,
        )
        return file_path

class DummyTTSClient:
    """Fallback TTS client when TTS module is not available."""
    
    def __init__(self, model_name: str = None):
        pass
    
    def list_models(self) -> list:
        return []
    
    def list_speakers(self) -> list:
        return []
    
    def synthesize_to_file(self, text: str, speaker: Optional[str] = None, 
                          language: Optional[str] = None, file_path: str = "output.wav") -> str:
        raise ImportError("TTS functionality not available. Please install coqui-tts for text-to-speech features.")
