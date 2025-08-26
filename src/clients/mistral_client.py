from typing import Any, cast

import requests

from src.config import settings


class MistralClient:
    def __init__(self) -> None:
        self.api_key: str | None = settings.mistral_api_key
        self.endpoint: str = "https://api.mistral.ai/v1/chat/completions"

    def generate_text(self, prompt: str) -> str:
        if not self.api_key:
            raise ValueError("MISTRAL_API_KEY not set")

        payload: dict[str, Any] = {
            "model": "mistral-medium",
            "messages": [{"role": "user", "content": prompt}],
        }

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

        r = requests.post(self.endpoint, headers=headers, json=payload)
        r.raise_for_status()
        data = cast(dict[str, Any], r.json())
        choices = cast(list[dict[str, Any]], data.get("choices", []))
        if not choices:
            return ""
        message = cast(dict[str, Any], choices[0].get("message", {}))
        content = cast(str, message.get("content", ""))
        return content
