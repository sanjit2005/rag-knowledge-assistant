# Development

Use `.env.example` as the configuration map. Never commit `.env`.

Local AI setup:
1. Install Ollama for Windows from https://ollama.com/download, with `irm https://ollama.com/install.ps1 | iex`, or with `winget install -e --id Ollama.Ollama`.
2. Start Ollama and verify it with `ollama --version`.
3. Pull the generation model with `ollama pull qwen3:4b`.
4. Pull the embedding model with `ollama pull nomic-embed-text`.
5. Verify both models with `ollama list`.
6. Keep `OLLAMA_BASE_URL=http://localhost:11434`, `OLLAMA_CHAT_MODEL=qwen3:4b`, `OLLAMA_EMBEDDING_MODEL=nomic-embed-text`, and `EMBEDDING_DIMENSIONS=768`.

Recommended loop:
1. Update the smallest coherent backend or frontend slice.
2. Add or update tests.
3. Run the relevant test command.
4. Update docs when behavior changes.

Useful commands:
- `cd backend && pytest`
- `cd backend && alembic upgrade head`
- `cd backend && uvicorn app.main:app --reload`
- `cd frontend && npm test`
- `cd frontend && npm run build`

Optional Ollama integration test:
- `cd backend && $env:RUN_OLLAMA_INTEGRATION="1"; pytest tests/integration/test_ollama_optional.py`
