# clients/asr_client.py
import subprocess
from typing import Optional

class WhisperClient:
    """ # No changes needed in this file
    Client for speech-to-text via the Whisper CLI.
    """
    def __init__(self, whisper_cli_path: str = "whisper"):
        self.cli_path = whisper_cli_path

    def transcribe(self, audio_path: str, language: Optional[str] = None) -> str:
        """
        Transcribe audio to text.
        :param audio_path: Path to input audio file
        :param language: Optional ISO language hint
        :returns: Transcribed text
        """
        cmd = [self.cli_path, audio_path, "--model", "base"]
        if language:
            cmd += ["--language", language]
        result = subprocess.run(cmd, capture_output=True, check=True, text=True)
        return result.stdout.strip()
