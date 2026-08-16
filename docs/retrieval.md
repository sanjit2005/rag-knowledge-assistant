# Retrieval

Semantic retrieval embeds the query with Ollama `nomic-embed-text` and searches 768-dimensional pgvector values with configurable `top_k`. Keyword retrieval uses PostgreSQL text matching to catch exact identifiers and names. Hybrid retrieval combines normalized scores from both methods.

Initial reranking is a pass-through service. The interface can later call an external reranker without changing the conversation flow.

Relevance thresholds are configurable because similarity scores vary by embedding model and distance metric.
