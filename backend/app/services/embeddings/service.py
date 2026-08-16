import logging
from abc import ABC, abstractmethod

import httpx

from app.core.config import settings
from app.core.errors import ExternalServiceError

logger = logging.getLogger(__name__)


class EmbeddingService(ABC):
    @abstractmethod
    def embed_texts(self, texts: list[str]) -> list[list[float]]:
        raise NotImplementedError

    def embed_query(self, query: str) -> list[float]:
        return self.embed_texts([query])[0]


class OllamaEmbeddingService(EmbeddingService):
    def __init__(self, client: httpx.Client | None = None):
        self.client = client

    def embed_texts(self, texts: list[str]) -> list[list[float]]:
        filtered = [text for text in texts if text.strip()]
        if not filtered:
            return []
        if not settings.ollama_base_url or not settings.ollama_embedding_model:
            raise ExternalServiceError(
                "OLLAMA_BASE_URL and OLLAMA_EMBEDDING_MODEL must be configured."
            )
        try:
            close_client = self.client is None
            client = self.client or httpx.Client(timeout=settings.ollama_request_timeout)
            response = client.post(
                f"{settings.ollama_base_url.rstrip('/')}/api/embed",
                json={"model": settings.ollama_embedding_model, "input": filtered},
            )
            response.raise_for_status()
            payload = response.json()
        except httpx.HTTPStatusError as exc:
            logger.exception("embedding_request_failed")
            message = _ollama_error_message(exc.response)
            if "model" in message.lower():
                raise ExternalServiceError(
                    f"Ollama embedding model '{settings.ollama_embedding_model}' is not available. "
                    f"Pull it with: ollama pull {settings.ollama_embedding_model}"
                ) from exc
            raise ExternalServiceError(f"Ollama embedding request failed: {message}") from exc
        except httpx.RequestError as exc:
            logger.exception("embedding_request_failed")
            raise ExternalServiceError(
                f"Could not connect to Ollama at {settings.ollama_base_url}."
            ) from exc
        except ValueError as exc:
            logger.exception("embedding_response_invalid")
            raise ExternalServiceError("Ollama embedding response was not valid JSON.") from exc
        finally:
            if "close_client" in locals() and close_client:
                client.close()

        embeddings = payload.get("embeddings")
        if embeddings is None and "embedding" in payload:
            embeddings = [payload["embedding"]]
        if not isinstance(embeddings, list):
            raise ExternalServiceError("Ollama embedding response did not include embeddings.")
        for embedding in embeddings:
            if len(embedding) != settings.embedding_dimensions:
                raise ExternalServiceError(
                    "Ollama embedding dimension mismatch: "
                    f"expected {settings.embedding_dimensions}, got {len(embedding)}."
                )
        return embeddings


class DeterministicEmbeddingService(EmbeddingService):
    """Small deterministic embedding service for tests and local dry-runs."""

    def __init__(self, dimensions: int = 16):
        self.dimensions = dimensions

    def embed_texts(self, texts: list[str]) -> list[list[float]]:
        vectors = []
        for text in texts:
            vector = [0.0] * self.dimensions
            for index, char in enumerate(text.lower()):
                vector[index % self.dimensions] += (ord(char) % 31) / 31
            magnitude = sum(value * value for value in vector) ** 0.5 or 1.0
            vectors.append([value / magnitude for value in vector])
        return vectors


def _ollama_error_message(response: httpx.Response) -> str:
    try:
        payload = response.json()
    except ValueError:
        return response.text or response.reason_phrase
    if isinstance(payload, dict):
        error = payload.get("error")
        if isinstance(error, str) and error:
            return error
    return response.reason_phrase
