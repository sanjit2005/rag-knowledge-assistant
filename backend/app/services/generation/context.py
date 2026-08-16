from dataclasses import dataclass

from app.services.retrieval.types import RetrievedChunk


@dataclass(frozen=True)
class BuiltContext:
    text: str
    sources: list[RetrievedChunk]


class ContextBuilder:
    def __init__(self, max_chars: int = 12000):
        self.max_chars = max_chars

    def build(self, chunks: list[RetrievedChunk]) -> BuiltContext:
        parts: list[str] = []
        selected: list[RetrievedChunk] = []
        used = 0
        for index, chunk in enumerate(chunks, start=1):
            header = (
                f"SOURCE {index}\n"
                f"Document: {chunk.document_name}\n"
                f"Page: {chunk.page_number or 'Unknown'}\n"
                f"Section: {chunk.section or 'Unknown'}\n\n"
            )
            section = f"{header}{chunk.text.strip()}\n"
            if used + len(section) > self.max_chars and selected:
                break
            parts.append(section)
            selected.append(chunk)
            used += len(section)
        return BuiltContext(text="\n---\n".join(parts), sources=selected)

