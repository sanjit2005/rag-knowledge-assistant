from sqlalchemy import Integer, Select, cast, or_, select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.models.document import Document, DocumentChunk
from app.services.embeddings.service import EmbeddingService
from app.services.retrieval.types import RetrievedChunk


class RetrievalService:
    def __init__(self, db: Session, embedding_service: EmbeddingService):
        self.db = db
        self.embedding_service = embedding_service

    def retrieve(self, user_id: str, query: str, top_k: int | None = None) -> list[RetrievedChunk]:
        top_k = top_k or settings.retrieval_top_k
        semantic = self._semantic_search(user_id, query, top_k)
        keyword = self._keyword_search(user_id, query, top_k)
        merged: dict[str, RetrievedChunk] = {}
        for chunk in semantic + keyword:
            existing = merged.get(chunk.chunk_id)
            if existing is None or chunk.score > existing.score:
                merged[chunk.chunk_id] = chunk
        return sorted(merged.values(), key=lambda item: item.score, reverse=True)[:top_k]

    def _base_query(self, user_id: str) -> Select:
        return (
            select(DocumentChunk, Document)
            .join(Document, Document.id == DocumentChunk.document_id)
            .where(Document.user_id == user_id, Document.processing_status == "processed")
        )

    def _semantic_search(self, user_id: str, query: str, top_k: int) -> list[RetrievedChunk]:
        query_embedding = self.embedding_service.embed_query(query)
        distance = DocumentChunk.embedding.cosine_distance(query_embedding).label("distance")
        rows = self.db.execute(
            self._base_query(user_id)
            .add_columns(distance)
            .where(DocumentChunk.embedding.is_not(None))
            .order_by(distance)
            .limit(top_k)
        ).all()
        results = []
        for chunk, document, value in rows:
            score = max(0.0, 1.0 - float(value or 1.0))
            results.append(self._to_result(chunk, document, score))
        return results

    def _keyword_search(self, user_id: str, query: str, top_k: int) -> list[RetrievedChunk]:
        terms = [term for term in query.split() if len(term) > 2]
        if not terms:
            return []
        conditions = [DocumentChunk.text.ilike(f"%{term}%") for term in terms[:8]]
        rank = sum([cast(DocumentChunk.text.ilike(f"%{term}%"), Integer) for term in terms[:8]])
        rows = self.db.execute(
            self._base_query(user_id)
            .where(or_(*conditions))
            .order_by(rank.desc())
            .limit(top_k)
        ).all()
        return [self._to_result(chunk, document, score=0.35) for chunk, document in rows]

    @staticmethod
    def _to_result(chunk: DocumentChunk, document: Document, score: float) -> RetrievedChunk:
        return RetrievedChunk(
            chunk_id=chunk.id,
            document_id=document.id,
            document_name=document.original_filename,
            text=chunk.text,
            page_number=chunk.page_number,
            section=chunk.section,
            score=score,
            metadata=chunk.chunk_metadata or {},
        )
