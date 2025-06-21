import requests
from typing import List, Dict, Generator, Optional
import json # Import standard json library

class LLMClient:
    def __init__( # No changes needed in this file
        self,
        endpoint: str = "https://llm.srv.webis.de/api/chat",
        model: str = "default",
        timeout: float = 30.0,
    ):
        self.endpoint = endpoint
        self.model = model
        self.timeout = timeout

    def stream_chat(
        self,
        messages: List[Dict[str, str]],
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
    ) -> Generator[str, None, None]:
        payload = {
            "model": self.model,
            "messages": messages,
            "stream": True,  # Correct: Request a streaming response from the API
        }
        if temperature is not None:
            payload["temperature"] = temperature
        if max_tokens is not None:
            payload["max_tokens"] = max_tokens

        resp = requests.post(
            self.endpoint,
            json=payload,
            headers={"Content-Type": "application/json"},
            timeout=self.timeout,
            stream=True,  # Correct: Tell 'requests' library to handle as a stream
        )
        resp.raise_for_status()

        for line in resp.iter_lines(decode_unicode=True):
            if line:  # Process non-empty lines
                try:
                    # Each non-empty line is expected to be a JSON object
                    chunk_data = json.loads(line)
                    content = chunk_data.get("message", {}).get("content", "")
                    if content:  # Yield content if it's not empty
                        yield content
                except json.JSONDecodeError:
                    print(f"Warning: Could not decode JSON: {line}")  # Log the error
                    # pass # Skip lines that are not valid JSON
            # else: skip empty lines if `not line`
                # Each non-empty line is expected to be a JSON object
