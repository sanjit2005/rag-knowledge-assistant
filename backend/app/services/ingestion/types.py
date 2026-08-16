from dataclasses import dataclass, field


@dataclass(frozen=True)
class TextBlock:
    text: str
    page_number: int | None = None
    section: str | None = None
    metadata: dict = field(default_factory=dict)


@dataclass(frozen=True)
class LoadedDocument:
    blocks: list[TextBlock]
    page_count: int | None = None
    metadata: dict = field(default_factory=dict)


@dataclass(frozen=True)
class Chunk:
    text: str
    chunk_index: int
    page_number: int | None = None
    section: str | None = None
    metadata: dict = field(default_factory=dict)

