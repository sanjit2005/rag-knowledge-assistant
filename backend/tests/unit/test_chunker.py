from app.services.ingestion.chunker import ChunkingConfig, TextChunker
from app.services.ingestion.types import TextBlock


def make_chunker() -> TextChunker:
    return TextChunker(ChunkingConfig(chunk_size=80, chunk_overlap=10, min_chunk_size=10, max_chunk_size=100))


def test_short_document_is_single_chunk() -> None:
    chunks = make_chunker().chunk([TextBlock("A short policy paragraph.", page_number=2, section="Policy")])

    assert len(chunks) == 1
    assert chunks[0].page_number == 2
    assert chunks[0].section == "Policy"


def test_long_document_uses_overlap() -> None:
    text = " ".join(f"word{i}" for i in range(80))
    chunks = make_chunker().chunk([TextBlock(text)])

    assert len(chunks) > 1
    assert chunks[0].chunk_index == 0
    assert chunks[1].chunk_index == 1
    assert chunks[0].text[-10:].strip() in chunks[1].text


def test_empty_document_produces_no_chunks() -> None:
    assert make_chunker().chunk([TextBlock("   ")]) == []


def test_unicode_text_is_preserved() -> None:
    chunks = make_chunker().chunk([TextBlock("Cafeteria policy: café expenses are reimbursable.")])

    assert "café" in chunks[0].text

