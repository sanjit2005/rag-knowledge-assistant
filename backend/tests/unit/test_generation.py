import httpx
import pytest

from app.core.config import settings
from app.core.errors import ExternalServiceError
from app.services.generation.service import OllamaGenerationService


class FakeGenerationClient:
    def __init__(self, response: httpx.Response | Exception):
        self.response = response
        self.requests: list[dict] = []

    def post(self, url: str, json: dict) -> httpx.Response:
        self.requests.append({"url": url, "json": json})
        if isinstance(self.response, Exception):
            raise self.response
        return self.response


def ollama_response(status_code: int, payload: dict) -> httpx.Response:
    request = httpx.Request("POST", "http://localhost:11434/api/chat")
    return httpx.Response(status_code, json=payload, request=request)


def configure_ollama(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(settings, "ollama_base_url", "http://localhost:11434")
    monkeypatch.setattr(settings, "ollama_chat_model", "qwen3:4b")


def test_ollama_generation_sends_grounded_context_and_preserves_citation(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    configure_ollama(monkeypatch)
    client = FakeGenerationClient(
        ollama_response(200, {"message": {"content": "Employees receive 20 days [SOURCE 1]."}})
    )

    answer = OllamaGenerationService(client=client).generate_answer(
        question="How much annual leave do employees receive?",
        context="SOURCE 1\nEmployees receive 20 days of annual leave.",
        history=[{"role": "user", "content": "Tell me about leave."}],
    )

    request = client.requests[0]["json"]
    assert answer == "Employees receive 20 days [SOURCE 1]."
    assert request["model"] == "qwen3:4b"
    assert request["stream"] is False
    assert "Answer using only the supplied context" in request["messages"][0]["content"]
    assert "SOURCE 1" in request["messages"][1]["content"]


def test_ollama_generation_connection_failure_is_clear(monkeypatch: pytest.MonkeyPatch) -> None:
    configure_ollama(monkeypatch)
    request = httpx.Request("POST", "http://localhost:11434/api/chat")
    client = FakeGenerationClient(httpx.ConnectError("connection refused", request=request))

    with pytest.raises(ExternalServiceError, match="Could not connect to Ollama"):
        OllamaGenerationService(client=client).generate_answer("Question?", "Context", [])


def test_ollama_generation_missing_model_is_clear(monkeypatch: pytest.MonkeyPatch) -> None:
    configure_ollama(monkeypatch)
    request = httpx.Request("POST", "http://localhost:11434/api/chat")
    response = httpx.Response(404, json={"error": "model not found"}, request=request)
    client = FakeGenerationClient(response)

    with pytest.raises(ExternalServiceError, match="qwen3:4b"):
        OllamaGenerationService(client=client).generate_answer("Question?", "Context", [])


def test_ollama_query_rewrite_uses_history(monkeypatch: pytest.MonkeyPatch) -> None:
    configure_ollama(monkeypatch)
    client = FakeGenerationClient(
        ollama_response(200, {"message": {"content": "annual leave policy"}})
    )

    query = OllamaGenerationService(client=client).rewrite_query(
        "What about that policy?",
        [{"role": "user", "content": "Tell me about annual leave."}],
    )

    assert query == "annual leave policy"
    assert "Latest question" in client.requests[0]["json"]["messages"][1]["content"]
