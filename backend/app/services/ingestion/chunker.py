from dataclasses import dataclass

from app.services.ingestion.types import Chunk, TextBlock


@dataclass(frozen=True)
class ChunkingConfig:
    chunk_size: int
    chunk_overlap: int
    min_chunk_size: int
    max_chunk_size: int


class TextChunker:
    def __init__(self, config: ChunkingConfig):
        if config.chunk_overlap >= config.chunk_size:
            raise ValueError("chunk_overlap must be smaller than chunk_size")
        self.config = config

    def chunk(self, blocks: list[TextBlock]) -> list[Chunk]:
        chunks: list[Chunk] = []
        for block in blocks:
            chunks.extend(self._chunk_block(block, start_index=len(chunks)))
        return chunks

    def _chunk_block(self, block: TextBlock, start_index: int) -> list[Chunk]:
        text = block.text.strip()
        if not text:
            return []
        if len(text) <= self.config.max_chunk_size:
            return [
                Chunk(
                    text=text,
                    chunk_index=start_index,
                    page_number=block.page_number,
                    section=block.section,
                    metadata=block.metadata,
                )
            ]

        chunks: list[Chunk] = []
        start = 0
        while start < len(text):
            end = min(start + self.config.chunk_size, len(text))
            split = self._best_split(text, start, end)
            piece = text[start:split].strip()
            if len(piece) >= self.config.min_chunk_size or not chunks:
                chunks.append(
                    Chunk(
                        text=piece,
                        chunk_index=start_index + len(chunks),
                        page_number=block.page_number,
                        section=block.section,
                        metadata=block.metadata,
                    )
                )
            if split >= len(text):
                break
            next_start = max(split - self.config.chunk_overlap, start + 1)
            if next_start > 0 and next_start < len(text) and not text[next_start - 1].isspace():
                boundary = text.rfind(" ", 0, next_start)
                if boundary > start:
                    next_start = boundary + 1
            start = next_start
        return chunks

    @staticmethod
    def _best_split(text: str, start: int, end: int) -> int:
        if end >= len(text):
            return len(text)
        window = text[start:end]
        for marker in ["\n\n", ". ", "\n", " "]:
            index = window.rfind(marker)
            if index > len(window) * 0.5:
                return start + index + len(marker)
        return end
