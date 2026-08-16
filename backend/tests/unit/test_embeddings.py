import httpx
import pytest

from app.core.config import settings
from app.core.errors import ExternalServiceError
from app.models.document import DocumentChunk
from app.services.embeddings.service import DeterministicEmbeddingService
from app.services.embeddings.service import OllamaEmbeddingService


class FakeEmbeddingClient:
    def __init__(self, response: httpx.Response | Exception):
        self.response = response
        self.requests: list[dict] = []

    def post(self, url: str, json: dict) -> httpx.Response:
        self.requests.append({"url": url, "json": json})
        if isinstance(self.response, Exception):
            raise self.response
        return self.response


def ollama_response(status_code: int, payload: dict) -> httpx.Response:
    request = httpx.Request("POST", "http://localhost:11434/api/embed")
    return httpx.Response(status_code, json=payload, request=request)


def test_deterministic_embedding_shape_and_repeatability() -> None:
    service = DeterministicEmbeddingService(dimensions=8)

    first = service.embed_texts(["annual leave"])[0]
    second = service.embed_texts(["annual leave"])[0]

    assert len(first) == 8
    assert first == second


def test_ollama_embedding_service_returns_768_dimensional_vectors(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(settings, "ollama_base_url", "http://localhost:11434")
    monkeypatch.setattr(settings, "ollama_embedding_model", "nomic-embed-text")
    monkeypatch.setattr(settings, "embedding_dimensions", 768)
    client = FakeEmbeddingClient(ollama_response(200, {"embeddings": [[0.1] * 768]}))

    embeddings = OllamaEmbeddingService(client=client).embed_texts(["annual leave"])

    assert len(embeddings) == 1
    assert len(embeddings[0]) == 768
    assert client.requests[0]["json"]["model"] == "nomic-embed-text"


def test_ollama_embedding_service_validates_dimensions(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(settings, "ollama_base_url", "http://localhost:11434")
    monkeypatch.setattr(settings, "ollama_embedding_model", "nomic-embed-text")
    monkeypatch.setattr(settings, "embedding_dimensions", 768)
    client = FakeEmbeddingClient(ollama_response(200, {"embeddings": [[0.1] * 767]}))

    with pytest.raises(ExternalServiceError, match="dimension mismatch"):
        OllamaEmbeddingService(client=client).embed_texts(["annual leave"])


def test_ollama_embedding_connection_failure_is_clear(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(settings, "ollama_base_url", "http://localhost:11434")
    monkeypatch.setattr(settings, "ollama_embedding_model", "nomic-embed-text")
    request = httpx.Request("POST", "http://localhost:11434/api/embed")
    client = FakeEmbeddingClient(httpx.ConnectError("connection refused", request=request))

    with pytest.raises(ExternalServiceError, match="Could not connect to Ollama"):
        OllamaEmbeddingService(client=client).embed_texts(["annual leave"])


def test_ollama_embedding_missing_model_is_clear(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(settings, "ollama_base_url", "http://localhost:11434")
    monkeypatch.setattr(settings, "ollama_embedding_model", "nomic-embed-text")
    request = httpx.Request("POST", "http://localhost:11434/api/embed")
    response = httpx.Response(404, json={"error": "model not found"}, request=request)
    client = FakeEmbeddingClient(response)

    with pytest.raises(ExternalServiceError, match="nomic-embed-text"):
        OllamaEmbeddingService(client=client).embed_texts(["annual leave"])


def test_document_chunk_embedding_column_uses_768_dimensions() -> None:
    assert DocumentChunk.__table__.c.embedding.type.dim == 768
