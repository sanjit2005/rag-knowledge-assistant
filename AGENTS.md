# RAG Knowledge Assistant

## Purpose
Build and maintain a production-minded Retrieval-Augmented Generation knowledge assistant for private user documents.

## Architecture Map
- `backend/app/api`: FastAPI routers and HTTP concerns.
- `backend/app/core`: configuration, security, logging, and errors.
- `backend/app/db`: SQLAlchemy engine/session setup.
- `backend/app/models`: database models.
- `backend/app/schemas`: Pydantic request/response contracts.
- `backend/app/services`: ingestion, embeddings, retrieval, generation, conversations, documents, and auth.
- `backend/app/repositories`: persistence helpers.
- `frontend/src`: React application, API client, views, components, hooks, and types.
- `docs`: detailed architecture and operating documentation.
- `evals`: evaluation datasets and scripts.

## Technology Choices
- Frontend: React, TypeScript, Vite, Tailwind CSS.
- Backend: Python, FastAPI, Pydantic, SQLAlchemy, Alembic.
- Database: PostgreSQL with pgvector.
- LLM and embeddings: OpenAI behind provider interfaces.

## Durable Rules
- Keep provider-specific code behind service interfaces.
- Do not use LangChain for the core RAG pipeline.
- Do not hardcode secrets, credentials, or model names.
- Do not return database models directly from APIs.
- Enforce user ownership in services and API handlers.
- Keep `AGENTS.md` concise; place detailed docs in `docs/`.
- Update docs when architecture, setup, or API behavior changes.

## Commands
- Backend tests: `cd backend && pytest`
- Backend dev server: `cd backend && uvicorn app.main:app --reload`
- Frontend dev server: `cd frontend && npm run dev`
- Frontend tests: `cd frontend && npm test`
- Frontend build: `cd frontend && npm run build`
- Docker local stack: `docker compose up --build`

