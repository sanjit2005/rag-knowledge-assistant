# RAG Design

The RAG system keeps retrieval explicit. The LLM does not search documents; it receives only selected context chunks with source numbers.

Core components:
- `EmbeddingService`: provider abstraction for text embeddings. The default implementation calls Ollama `nomic-embed-text` and validates 768-dimensional vectors.
- `RetrievalService`: semantic and keyword retrieval over user-owned chunks.
- `RerankingService`: optional interface with a pass-through default.
- `ContextBuilder`: converts ranked chunks into bounded LLM context.
- `RelevanceValidator`: decides whether evidence is sufficient.
- `GenerationService`: provider abstraction for grounded answer generation. The default implementation calls Ollama `qwen3:4b`.
- `ConversationService`: orchestrates messages, retrieval, generation, and citation persistence.
