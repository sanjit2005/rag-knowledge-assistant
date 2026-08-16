# Architecture

The application is split into a React frontend and a FastAPI backend. The backend owns all document processing, retrieval, generation, authentication, and authorization.

## Backend Layers
- API routers validate requests and translate service errors to HTTP responses.
- Services own business behavior and RAG pipeline steps.
- Repositories isolate persistence patterns where a query is reused or nontrivial.
- Models define SQLAlchemy persistence only.
- Schemas define external API contracts.

## RAG Flow
Ingestion: upload -> loader -> normalization -> chunking -> Ollama embeddings -> `document_chunks`.

Question answering: user message -> optional rewrite -> retrieval -> reranking hook -> context builder -> relevance validation -> Ollama generation -> citations.

## Local AI Provider
The default provider is Ollama running locally. Generation uses `OLLAMA_CHAT_MODEL`, and embeddings use `OLLAMA_EMBEDDING_MODEL`. Provider calls stay behind `GenerationService` and `EmbeddingService` so the RAG orchestration does not depend on Ollama directly.

## Ownership
Every document, conversation, and message is scoped by authenticated user identity. The backend never trusts user-supplied user IDs.
