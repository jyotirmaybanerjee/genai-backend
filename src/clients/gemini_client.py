import base64
import imghdr
import logging

import requests

from src.config import settings

logger = logging.getLogger(__name__)


def get_mime_type(image_bytes: bytes) -> str:
    kind = imghdr.what(None, h=image_bytes)
    if kind == "jpeg":
        return "image/jpeg"
    elif kind == "png":
        return "image/png"
    else:
        raise ValueError(f"Unsupported image type: {kind}")


class GeminiClient:
    def __init__(self, api_key: str | None = None, model: str = "gemini-1.5-flash") -> None:
        self.api_key = api_key or settings.gemini_api_key
        self.model = model
        self.base_url_text = (
            f"https://generativelanguage.googleapis.com/v1/models/{self.model}:generateContent"
        )
        self.base_url_vision = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash-preview-image-generation:generateContent"

        if not self.api_key:
            raise ValueError("GEMINI_API_KEY is required for GeminiClient")

    def generate_multimodal(self, prompt: str, image_bytes_list: list[bytes]) -> str:
        """
        prompt: str
        image_bytes_list: list of bytes (one per image)
        """
        parts_payload: list[dict[str, object]] = [{"text": prompt}]

        for _i, img_bytes in enumerate(image_bytes_list):
            mime = get_mime_type(img_bytes)
            parts_payload.append(
                {
                    "inline_data": {
                        "mime_type": mime,
                        "data": base64.b64encode(img_bytes).decode(),
                    }
                }
            )

        payload: dict[str, object] = {
            "contents": [
                {
                    "parts": parts_payload,
                }
            ]
        }

        r = requests.post(
            f"{self.base_url_text}?key={self.api_key}",
            json=payload,
            timeout=30,
        )

        if r.status_code != 200:
            raise requests.HTTPError(
                f"Gemini API Error {r.status_code}: {r.text}",
                response=r,
            )

        data = r.json()

        # Handle the response more robustly
        try:
            # Extract all text parts and combine them
            candidates = data.get("candidates", [])
            if not candidates:
                raise ValueError("No candidates in response")

            content = candidates[0].get("content", {})
            parts = content.get("parts", [])

            # Combine all text parts
            text_parts: list[str] = []
            for part in parts:
                if isinstance(part, dict) and "text" in part:
                    text_val = part.get("text")
                    if isinstance(text_val, str):
                        text_parts.append(text_val)

            if not text_parts:
                raise ValueError("No text content in response")

            # Join all text parts with proper spacing
            combined_text = " ".join(text_parts).strip()
            return combined_text

        except (KeyError, IndexError) as e:
            # Fallback to original method if structure is different
            logger.warning(f"Unexpected response structure: {e}")
            return str(data["candidates"][0]["content"]["parts"][0]["text"])

    def generate_text(self, prompt: str) -> str:
        payload = {"contents": [{"parts": [{"text": prompt}]}]}

        r = requests.post(
            f"{self.base_url_text}?key={self.api_key}",
            json=payload,
            timeout=60,  # or even 90 if needed
        )

        if r.status_code != 200:
            raise requests.HTTPError(f"Gemini API Error {r.status_code}: {r.text}", response=r)

        if r.status_code == 200:
            # SUCCESS: Return the parsed object
            data = r.json()
            return str(data["candidates"][0]["content"]["parts"][0]["text"])
        else:
            # FAILURE: Print the error and return None
            print(f"API Error ({r.status_code}): {r.text}")
            return ""

    def generate_image(self, prompt: str) -> bytes:
        payload = {
            "prompt": {"text": prompt},
            "mimeType": "image/png",
            "width": 512,
            "height": 512,
        }
        response = requests.post(
            f"{self.base_url_vision}?key={self.api_key}", json=payload, timeout=60
        )
        response.raise_for_status()
        # Gemini Vision returns base64-encoded image in "imageData"
        image_base64 = response.json()["image"]["imageData"]
        return base64.b64decode(image_base64)
