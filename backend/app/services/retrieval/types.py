from dataclasses import dataclass


@dataclass(frozen=True)
class RetrievedChunk:
    chunk_id: str
    document_id: str
    document_name: str
    text: str
    page_number: int | None
    section: str | None
    score: float
    metadata: dict

