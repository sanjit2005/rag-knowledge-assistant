# Database Schema

Tables:
- `users`: email, password hash, timestamps.
- `documents`: owner, filenames, type, size, storage path, status, parsing metadata.
- `document_chunks`: document relationship, chunk text, metadata, 768-dimensional pgvector embedding.
- `conversations`: owner and title.
- `messages`: conversation role/content.
- `message_sources`: assistant-message to chunk citations.

Indexes are added for ownership lookups, document status, chunk document relationships, and vector similarity.

The Ollama migration changes embeddings from the former 1536-dimensional shape to `vector(768)` for `nomic-embed-text`. If existing development chunks already have embeddings, the migration aborts instead of deleting or coercing them. Re-ingest documents or intentionally reset the local database volume before rerunning the migration.
