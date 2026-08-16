# Ingestion

Supported formats are PDF, DOCX, and TXT. Upload handling validates extension, MIME type where available, file size, empty files, and storage path safety.

Loaders return structured text blocks with optional page, section, and metadata. Missing parser metadata is stored as null instead of invented values.

Chunking is configurable through environment variables and preserves document, page, section, and chunk index metadata.

