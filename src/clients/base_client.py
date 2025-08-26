# src/clients/base_client.py
from abc import ABC, abstractmethod
from typing import Dict, Any, Optional, List


class BaseModelClient(ABC):
    """Abstract base class for model clients (text / multimodal)."""

    @abstractmethod
    def generate_text(self, prompt: str, **kwargs) -> Dict[str, Any]:
        """Generate text from a prompt. Returns parsed JSON/dict with canonical fields."""
        raise NotImplementedError

    @abstractmethod
    def generate_multimodal(self,
                           prompt: str,
                           image_bytes_list: Optional[List[bytes]] = None,
                           **kwargs) -> Dict[str, Any]:
        """Generate multimodal output. Accepts a list of image bytes (can be empty)."""
        raise NotImplementedError
