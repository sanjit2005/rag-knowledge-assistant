from abc import ABC, abstractmethod

from app.services.retrieval.types import RetrievedChunk


class RerankingService(ABC):
    @abstractmethod
    def rerank(self, query: str, chunks: list[RetrievedChunk], top_k: int) -> list[RetrievedChunk]:
        raise NotImplementedError


class PassthroughRerankingService(RerankingService):
    def rerank(self, query: str, chunks: list[RetrievedChunk], top_k: int) -> list[RetrievedChunk]:
        return chunks[:top_k]

