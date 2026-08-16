import logging
from abc import ABC, abstractmethod

import httpx

from app.core.config import settings
from app.core.errors import ExternalServiceError

logger = logging.getLogger(__name__)


class GenerationService(ABC):
    @abstractmethod
    def generate_answer(self, question: str, context: str, history: list[dict[str, str]]) -> str:
        raise NotImplementedError

    @abstractmethod
    def rewrite_query(self, question: str, history: list[dict[str, str]]) -> str:
        raise NotImplementedError


class OllamaGenerationService(GenerationService):
    def __init__(self, client: httpx.Client | None = None):
        self.client = client

    def generate_answer(self, question: str, context: str, history: list[dict[str, str]]) -> str:
        if not settings.ollama_base_url or not settings.ollama_chat_model:
            raise ExternalServiceError("OLLAMA_BASE_URL and OLLAMA_CHAT_MODEL must be configured.")
        instructions = (
            "Answer using only the supplied context. Prefer document evidence over general knowledge. "
            "If the context is insufficient, say you could not find enough information. Cite sources "
            "inline using [SOURCE n] only when the source supports the claim. Keep the answer concise "
            "and do not include reasoning or hidden thought."
        )
        user_content = f"/no_think\nConversation history:\n{history}\n\nContext:\n{context}\n\nQuestion: {question}"
        return self._chat(
            [
                {"role": "system", "content": instructions},
                {"role": "user", "content": user_content},
            ],
            failure_log="generation_request_failed",
        )

    def rewrite_query(self, question: str, history: list[dict[str, str]]) -> str:
        if not history or not settings.ollama_base_url or not settings.ollama_chat_model:
            return question
        instructions = (
            "Rewrite the user's latest question as a standalone retrieval query only if it depends on "
            "conversation context. If it is already standalone, return it unchanged."
        )
        try:
            rewritten = self._chat(
                [
                    {"role": "system", "content": instructions},
                    {"role": "user", "content": f"History: {history[-6:]}\nLatest question: {question}"},
                ],
                failure_log="query_rewrite_failed",
            )
        except ExternalServiceError:
            logger.warning("query_rewrite_failed", exc_info=True)
            return question
        return rewritten.strip() or question

    def _chat(self, messages: list[dict[str, str]], failure_log: str) -> str:
        try:
            close_client = self.client is None
            timeout = min(settings.ollama_request_timeout, 20.0)
            client = self.client or httpx.Client(timeout=timeout)
            response = client.post(
                f"{settings.ollama_base_url.rstrip('/')}/api/chat",
                json={
                    "model": settings.ollama_chat_model,
                    "messages": messages,
                    "stream": False,
                    "think": False,
                    "options": {"temperature": 0.1, "num_predict": 256},
                },
            )
            response.raise_for_status()
            payload = response.json()
        except httpx.HTTPStatusError as exc:
            logger.exception(failure_log)
            message = _ollama_error_message(exc.response)
            if "model" in message.lower():
                raise ExternalServiceError(
                    f"Ollama chat model '{settings.ollama_chat_model}' is not available. "
                    f"Pull it with: ollama pull {settings.ollama_chat_model}"
                ) from exc
            raise ExternalServiceError(f"Ollama generation request failed: {message}") from exc
        except httpx.TimeoutException as exc:
            logger.exception(failure_log)
            raise ExternalServiceError(
                f"Ollama generation timed out after {timeout:g} seconds."
            ) from exc
        except httpx.RequestError as exc:
            logger.exception(failure_log)
            raise ExternalServiceError(
                f"Could not connect to Ollama at {settings.ollama_base_url}."
            ) from exc
        except ValueError as exc:
            logger.exception("generation_response_invalid")
            raise ExternalServiceError("Ollama generation response was not valid JSON.") from exc
        finally:
            if "close_client" in locals() and close_client:
                client.close()

        message = payload.get("message")
        if not isinstance(message, dict) or not isinstance(message.get("content"), str):
            raise ExternalServiceError("Ollama generation response did not include message content.")
        return message["content"].strip()


class StubGenerationService(GenerationService):
    def generate_answer(self, question: str, context: str, history: list[dict[str, str]]) -> str:
        if not context.strip():
            return "I couldn't find enough information in the provided documents to answer that."
        return f"Based on the retrieved documents, here is the relevant information for: {question}"

    def rewrite_query(self, question: str, history: list[dict[str, str]]) -> str:
        if not history:
            return question
        return question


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
