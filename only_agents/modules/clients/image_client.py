# clients/image_client.py
import requests
import base64
import io
from typing import Optional
from PIL import Image

class WebisAPI: # No changes needed in this file
    """
    Client for the Illumulus Stable Diffusion backends with automatic fallback.
    """
    url = "https://stable-diffusion-illumulus-backend.srv.webis.de/generate_image"
    fallback = "https://stable-diffusion-xl-backend.srv.webis.de/backend"
    headers = {"Content-Type": "application/json"}
 
    def generate(self, prompt: str, num_images: int = 1, style: Optional[str] = None) -> str:
        full_prompt = prompt
        # Append style to prompt if provided and not the default placeholder
        if style and style != "(None)":
            full_prompt = f"{prompt}, in the style of {style.lower()}"
 
        print(f"🎨 [DEBUG-2] Full prompt for API: {full_prompt}")
        payload = {"text": full_prompt, "num_images": num_images}
        print(f"🎨 [DEBUG-3] Payload sent to API: {payload}")

        try:
            resp = requests.post(self.url, json=payload, headers=self.headers)
        except Exception:
            resp = requests.post(self.fallback, json=payload, headers=self.headers)

        # print(f"🎨 [DEBUG-4] API Response Status: {resp.status_code}")
        # print(f"🎨 [DEBUG-5] API Response Body: {resp.text}")

        resp.raise_for_status()
        data = resp.json()
        return data.get("generatedImgs", [None])[0]

class WebisImageClient:
    """
    Client for Illumulus image generation using WebisAPI.
    """
    def __init__(self, api_client: WebisAPI = None):
        self.api = api_client or WebisAPI()

    def generate_image(self, prompt: str, num_images: int = 1, style: Optional[str] = None) -> Image.Image:
        raw = self.api.generate(prompt, num_images, style=style)

        # # We truncate the output here in case it's a very long base64 string
        # print(f"🎨 [DEBUG-6] Raw data received from generate(): {str(raw)[:200]}...")

        if not raw:
            raise ValueError("Image generation failed because the API returned no data.")

        try:
            # First, assume the data is a base64 encoded string
            img_data = base64.b64decode(raw)
            return Image.open(io.BytesIO(img_data))
        except (TypeError, ValueError):
            # If base64 decoding fails, assume it's a URL
            try:
                resp = requests.get(raw)
                resp.raise_for_status()
                return Image.open(io.BytesIO(resp.content))
            except requests.exceptions.RequestException as e:
                raise IOError(f"Failed to process image data. It's not valid base64 or a reachable URL.") from e