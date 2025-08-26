from typing import Any

from _pytest.monkeypatch import MonkeyPatch

from src.service import AutoAIService


class DummyResp:
    def __init__(self, data: dict[str, Any], status: int = 200) -> None:
        self._data = data
        self.status_code = status

    def raise_for_status(self) -> None:
        if self.status_code >= 400:
            raise Exception("HTTP error")

    def json(self) -> dict[str, Any]:
        return self._data


def test_search_unsplash_image_found(monkeypatch: MonkeyPatch) -> None:
    service = AutoAIService()
    service.unsplash_api_key = "key"

    def fake_get(url: str, params: dict[str, Any], timeout: int) -> DummyResp:
        return DummyResp({"results": [{"urls": {"small": "http://img"}}]})

    monkeypatch.setattr("requests.get", fake_get)
    url = service.search_unsplash_image("pizza")
    assert url == "http://img"


def test_search_unsplash_image_not_found(monkeypatch: MonkeyPatch) -> None:
    service = AutoAIService()
    service.unsplash_api_key = "key"

    def fake_get(url: str, params: dict[str, Any], timeout: int) -> DummyResp:
        return DummyResp({"results": []})

    monkeypatch.setattr("requests.get", fake_get)
    url = service.search_unsplash_image("x")
    assert url is None


def test_clean_json_response() -> None:
    service = AutoAIService()
    wrapped = """```json
{"a":1}
```"""
    cleaned = service._clean_json_response(wrapped)
    assert cleaned == '{"a":1}'
