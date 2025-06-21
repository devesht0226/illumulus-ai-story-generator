# clients/image_client.py
import requests
import base64
import io
from PIL import Image

class WebisAPI: # No changes needed in this file
    """
    Client for the Illumulus Stable Diffusion backends with automatic fallback.
    """
    url = "https://stable-diffusion-illumulus-backend.srv.webis.de/generate_image"
    fallback = "https://stable-diffusion-xl-backend.srv.webis.de/backend"
    headers = {"Content-Type": "application/json"}

    def generate(self, prompt: str, num_images: int = 1) -> str:
        payload = {"text": prompt, "num_images": num_images}
        try:
            resp = requests.post(self.url, json=payload, headers=self.headers)
        except Exception:
            resp = requests.post(self.fallback, json=payload, headers=self.headers)
        resp.raise_for_status()
        data = resp.json()
        return data.get("generatedImgs", [None])[0]

class WebisImageClient:
    """
    Client for Illumulus image generation using WebisAPI.
    """
    def __init__(self, api_client: WebisAPI = None):
        self.api = api_client or WebisAPI()

    def generate_image(self, prompt: str, num_images: int = 1) -> Image.Image:
        raw = self.api.generate(prompt, num_images)
        try:
            img_data = base64.b64decode(raw)
            return Image.open(io.BytesIO(img_data))
        except Exception:
            resp = requests.get(raw)
            resp.raise_for_status()
            return Image.open(io.BytesIO(resp.content))