import logging
import mimetypes
from pathlib import Path
from uuid import uuid4

from fastapi import UploadFile
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.errors import NotFoundError, ValidationError
from app.models.document import Document, DocumentChunk
from app.models.user import User
from app.services.embeddings.service import EmbeddingService, OllamaEmbeddingService
from app.services.ingestion.chunker import ChunkingConfig, TextChunker
from app.services.ingestion.loaders import loader_for_extension

logger = logging.getLogger(__name__)

SUPPORTED_EXTENSIONS = {"pdf", "docx", "txt"}


class DocumentService:
    def __init__(self, db: Session, embedding_service: EmbeddingService | None = None):
        self.db = db
        self.embedding_service = embedding_service or OllamaEmbeddingService()

    def list_documents(self, user: User) -> list[Document]:
        return list(self.db.scalars(select(Document).where(Document.user_id == user.id).order_by(Document.created_at.desc())))

    def get_document(self, user: User, document_id: str) -> Document:
        document = self.db.scalar(select(Document).where(Document.id == document_id, Document.user_id == user.id))
        if document is None:
            raise NotFoundError("Document not found.")
        return document

    def delete_document(self, user: User, document_id: str) -> None:
        document = self.get_document(user, document_id)
        self.db.delete(document)
        self.db.commit()
        try:
            Path(document.storage_path).unlink(missing_ok=True)
        except OSError:
            logger.warning("document_file_delete_failed", extra={"document_id": document.id})

    def create_document(self, user: User, upload: UploadFile) -> Document:
        data = upload.file.read()
        if not data:
            raise ValidationError("Uploaded file is empty.")
        if len(data) > settings.max_upload_size:
            raise ValidationError("Uploaded file exceeds the configured size limit.")
        extension = Path(upload.filename or "").suffix.lower().lstrip(".")
        if extension not in SUPPORTED_EXTENSIONS:
            raise ValidationError("Unsupported file type. Upload PDF, DOCX, or TXT.")

        content_type = upload.content_type or mimetypes.guess_type(upload.filename or "")[0] or ""
        if content_type and not self._content_type_allowed(extension, content_type):
            raise ValidationError("File MIME type does not match a supported document type.")

        upload_dir = settings.upload_dir
        upload_dir.mkdir(parents=True, exist_ok=True)
        safe_name = f"{uuid4()}.{extension}"
        storage_path = upload_dir / safe_name
        with storage_path.open("wb") as target:
            target.write(data)

        document = Document(
            user_id=user.id,
            filename=safe_name,
            original_filename=Path(upload.filename or safe_name).name,
            file_type=extension,
            file_size=len(data),
            storage_path=str(storage_path),
            processing_status="uploaded",
            doc_metadata={"content_type": content_type},
        )
        self.db.add(document)
        self.db.commit()
        self.db.refresh(document)
        self.process_document(document)
        return document

    def process_document(self, document: Document) -> None:
        document.processing_status = "processing"
        document.processing_error = None
        self.db.commit()
        try:
            loaded = loader_for_extension(document.file_type).load(Path(document.storage_path))
            chunker = TextChunker(
                ChunkingConfig(
                    chunk_size=settings.chunk_size,
                    chunk_overlap=settings.chunk_overlap,
                    min_chunk_size=settings.min_chunk_size,
                    max_chunk_size=settings.max_chunk_size,
                )
            )
            chunks = chunker.chunk(loaded.blocks)
            if not chunks:
                raise ValidationError("No usable text could be extracted from this document.")
            embeddings = self.embedding_service.embed_texts([chunk.text for chunk in chunks])
            for chunk, embedding in zip(chunks, embeddings, strict=True):
                self.db.add(
                    DocumentChunk(
                        document_id=document.id,
                        chunk_index=chunk.chunk_index,
                        text=chunk.text,
                        embedding=embedding,
                        page_number=chunk.page_number,
                        section=chunk.section,
                        chunk_metadata=chunk.metadata,
                    )
                )
            document.page_count = loaded.page_count
            document.doc_metadata = {**(document.doc_metadata or {}), **loaded.metadata}
            document.processing_status = "processed"
            self.db.commit()
            logger.info("document_processed", extra={"document_id": document.id, "chunk_count": len(chunks)})
        except Exception as exc:
            document.processing_status = "failed"
            document.processing_error = str(exc)
            self.db.commit()
            logger.exception("document_processing_failed", extra={"document_id": document.id})

    @staticmethod
    def _content_type_allowed(extension: str, content_type: str) -> bool:
        allowed = {
            "pdf": {"application/pdf"},
            "docx": {"application/vnd.openxmlformats-officedocument.wordprocessingml.document", "application/zip"},
            "txt": {"text/plain", "application/octet-stream"},
        }
        return content_type in allowed[extension]
