import os

import httpx
import pytest


pytestmark = pytest.mark.skipif(
    os.getenv("RUN_OLLAMA_INTEGRATION") != "1",
    reason="Set RUN_OLLAMA_INTEGRATION=1 to run against a local Ollama instance.",
)


def test_ollama_required_models_respond() -> None:
    base_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434").rstrip("/")
    with httpx.Client(timeout=120.0) as client:
        tags = client.get(f"{base_url}/api/tags")
        tags.raise_for_status()
        models = {model["name"] for model in tags.json().get("models", [])}

        assert "qwen3:4b" in models
        assert "nomic-embed-text:latest" in models or "nomic-embed-text" in models

        embedding = client.post(
            f"{base_url}/api/embed",
            json={"model": "nomic-embed-text", "input": "annual leave"},
        )
        embedding.raise_for_status()
        assert len(embedding.json()["embeddings"][0]) == 768

        generation = client.post(
            f"{base_url}/api/chat",
            json={
                "model": "qwen3:4b",
                "messages": [{"role": "user", "content": "Reply with only: ok"}],
                "stream": False,
            },
        )
        generation.raise_for_status()
        assert generation.json()["message"]["content"].strip()
