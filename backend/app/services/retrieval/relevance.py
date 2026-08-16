from app.services.retrieval.types import RetrievedChunk


class RelevanceValidator:
    def __init__(self, threshold: float):
        self.threshold = threshold

    def has_sufficient_context(self, chunks: list[RetrievedChunk]) -> bool:
        if not chunks:
            return False
        return max(chunk.score for chunk in chunks) >= self.threshold

