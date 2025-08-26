import requests
from src.config import settings

class MistralClient:
    def __init__(self):
        self.api_key = settings.mistral_api_key
        self.endpoint = "https://api.mistral.ai/v1/chat/completions"

    def generate_text(self, prompt):
        if not self.api_key:
            raise ValueError("MISTRAL_API_KEY not set")

        payload = {
            "model": "mistral-medium",
            "messages": [{"role": "user", "content": prompt}]
        }

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }

        r = requests.post(self.endpoint, headers=headers, json=payload)
        r.raise_for_status()
        return r.json()["choices"][0]["message"]["content"]
