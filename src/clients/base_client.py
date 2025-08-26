# src/clients/base_client.py
from abc import ABC, abstractmethod
from typing import Any


class BaseModelClient(ABC):
    """Abstract base class for model clients (text / multimodal)."""

    @abstractmethod
    def generate_text(self, prompt: str, **kwargs: Any) -> str:
        """Generate text from a prompt. Returns generated text as a string."""
        raise NotImplementedError

    @abstractmethod
    def generate_multimodal(
        self,
        prompt: str,
        image_bytes_list: list[bytes] | None = None,
        **kwargs: Any,
    ) -> str:
        """Generate multimodal output. Accepts a list of image bytes (can be empty)."""
        raise NotImplementedError
