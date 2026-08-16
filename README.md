# RAG Knowledge Assistant

A full-stack Retrieval-Augmented Generation knowledge assistant for uploading private documents, indexing them in PostgreSQL with pgvector, and answering grounded questions with structured citations.

## Features
- JWT registration, login, and current-user endpoint.
- PDF, DOCX, and TXT upload and ingestion.
- Structure-aware text normalization and chunking.
- Local Ollama embedding and generation services behind interfaces.
- PostgreSQL storage with pgvector similarity search and keyword fallback.
- Conversation-aware question answering with source citations.
- React, TypeScript, Vite, and Tailwind frontend.
- Evaluation dataset and deterministic retrieval metrics.

## Prerequisites
- Python 3.11+ recommended.
- Node 20+.
- PostgreSQL with pgvector, or Docker Desktop for the compose stack.
- Ollama for local embeddings and answers.

The default local AI stack is Ollama with `qwen3:4b` for generation and `nomic-embed-text` for 768-dimensional embeddings.

## Setup
```bash
copy .env.example .env
```

Install Ollama for Windows from https://ollama.com/download, or install from PowerShell:

```powershell
irm https://ollama.com/install.ps1 | iex
```

If you prefer Windows Package Manager:

```powershell
winget install -e --id Ollama.Ollama
```

After installation, restart your terminal and verify Ollama is running:

```bash
ollama --version
ollama list
```

Pull the required local models. These downloads are large and should be done intentionally: `qwen3:4b` is several GB, and `nomic-embed-text` is much smaller but still a model download.

```bash
ollama pull qwen3:4b
ollama pull nomic-embed-text
ollama list
```

Start PostgreSQL with pgvector:

```bash
docker compose up -d db
```

Run the backend:

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -e ".[dev]"
alembic upgrade head
uvicorn app.main:app --reload
```

In another shell:
```bash
cd frontend
npm install
npm run dev
```

## Docker
```bash
docker compose up --build
```

The compose stack starts PostgreSQL with pgvector, the backend, and the frontend.

## Local RAG Smoke Test
1. Confirm `OLLAMA_BASE_URL`, `OLLAMA_CHAT_MODEL`, `OLLAMA_EMBEDDING_MODEL`, and `EMBEDDING_DIMENSIONS` are set from `.env.example`.
2. Open the frontend at `http://localhost:5173`.
3. Register or log in.
4. Upload a small TXT, PDF, or DOCX document.
5. Wait for processing to complete.
6. Ask a question that is answered by the uploaded document.

The backend does not require an OpenAI account or API key.

## Embedding Dimension Migration
The application now stores 768-dimensional vectors from `nomic-embed-text`. Fresh databases create `document_chunks.embedding` as `vector(768)`.

Existing development databases that already contain old 1536-dimensional embeddings are not modified silently. The `0002_ollama_768_embeddings` migration stops with a clear error if embedded chunks exist. Delete and re-ingest those documents, or intentionally reset the local Docker volume, then rerun migrations.

## Testing
```bash
cd backend
pytest

cd ../frontend
npm test
npm run build
```

## RAG Pipeline
Upload -> validate -> parse -> normalize -> chunk -> Ollama embed -> store in PostgreSQL/pgvector -> retrieve -> build grounded context -> Ollama generate answer -> persist citations.

## Evaluation
Evaluation data lives in `evals/datasets/qa.json`. Run:
```bash
python -m evals.scripts.evaluate_retrieval
```

See `docs/` for architecture, database, ingestion, retrieval, API, and evaluation details.
