import os
from typing import Any

from _pytest.monkeypatch import MonkeyPatch
from fastapi.testclient import TestClient

from src.api import app

# Configure environment for tests
os.environ.setdefault("ENVIRONMENT", "development")
os.environ.setdefault("API_KEYS", "test-key")

client = TestClient(app)

HEADERS: dict[str, str] = {"x-api-key": "test-key"}


class DummyService:
    def generate(self, prompt: str, image_bytes_list: list[bytes] | None = None) -> str:
        return f"generated:{prompt}:{len(image_bytes_list or [])}"

    def generate_recipe_with_image(self, prompt: str) -> dict[str, Any]:
        return {
            "type": "recipe_response",
            "recipes": [
                {
                    "id": "1",
                    "name": "Test",
                    "image_search_term": "x",
                    "ingredients": [],
                    "instructions": "",
                }
            ],
        }

    def generate_travel_plan(self, prompt: str) -> str:
        return "[]"

    def generate_with_selected_model(self, prompt: str, model: str = "gemini") -> str:
        return f"{model}:{prompt}"


def override_service() -> None:
    from src import api as api_module

    api_module.service = DummyService()  # type: ignore[assignment]


def test_health() -> None:
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


def test_generate_without_images(monkeypatch: MonkeyPatch) -> None:
    override_service()
    files: dict[str, Any] = {}
    data: dict[str, Any] = {"prompt": "hello"}
    r = client.post("/generate/", data=data, files=files, headers=HEADERS)
    assert r.status_code == 200
    body = r.json()
    assert body["result"].startswith("generated:hello:0")
    assert body["model_used"] == "mistral"


def test_generate_with_images(monkeypatch: MonkeyPatch) -> None:
    override_service()
    data: dict[str, Any] = {"prompt": "hello"}
    files = [("images", ("img.png", b"123", "image/png"))]
    r = client.post("/generate/", data=data, files=files, headers=HEADERS)
    assert r.status_code == 200
    body = r.json()
    assert body["result"].startswith("generated:hello:1")
    assert body["model_used"] == "gemini"


def test_recipe(monkeypatch: MonkeyPatch) -> None:
    override_service()
    r = client.post("/generate_recipe_with_image", json={"prompt": "x"}, headers=HEADERS)
    assert r.status_code == 200
    body = r.json()
    assert body["type"] == "recipe_response"
    assert isinstance(body["recipes"], list)


def test_travel_plan(monkeypatch: MonkeyPatch) -> None:
    override_service()
    r = client.post("/travel_plan", json={"prompt": "paris"}, headers=HEADERS)
    assert r.status_code == 200
    assert r.json()["result"] == "[]"


def test_multimodelchat(monkeypatch: MonkeyPatch) -> None:
    override_service()
    r = client.post("/multimodelchat", json={"prompt": "hi", "model": "gemini"}, headers=HEADERS)
    assert r.status_code == 200
    assert r.json()["result"].startswith("gemini:hi")
