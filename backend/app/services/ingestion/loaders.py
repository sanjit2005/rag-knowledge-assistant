from abc import ABC, abstractmethod
from pathlib import Path

from docx import Document as DocxDocument
from pypdf import PdfReader

from app.services.ingestion.normalizer import normalize_blocks
from app.services.ingestion.types import LoadedDocument, TextBlock


class DocumentLoader(ABC):
    @abstractmethod
    def load(self, path: Path) -> LoadedDocument:
        raise NotImplementedError


class TXTLoader(DocumentLoader):
    def load(self, path: Path) -> LoadedDocument:
        text = path.read_text(encoding="utf-8", errors="replace")
        blocks = normalize_blocks([TextBlock(text=text)])
        return LoadedDocument(blocks=blocks, page_count=None, metadata={"format": "txt"})


class PDFLoader(DocumentLoader):
    def load(self, path: Path) -> LoadedDocument:
        reader = PdfReader(str(path))
        blocks = []
        for index, page in enumerate(reader.pages, start=1):
            text = page.extract_text() or ""
            blocks.append(TextBlock(text=text, page_number=index, metadata={"format": "pdf"}))
        return LoadedDocument(
            blocks=normalize_blocks(blocks),
            page_count=len(reader.pages),
            metadata={"format": "pdf", "title": reader.metadata.title if reader.metadata else None},
        )


class DOCXLoader(DocumentLoader):
    def load(self, path: Path) -> LoadedDocument:
        doc = DocxDocument(str(path))
        blocks = []
        current_section: str | None = None
        for paragraph in doc.paragraphs:
            text = paragraph.text.strip()
            if not text:
                continue
            style = paragraph.style.name.lower() if paragraph.style else ""
            if "heading" in style:
                current_section = text
            blocks.append(TextBlock(text=text, section=current_section, metadata={"style": style, "format": "docx"}))
        return LoadedDocument(blocks=normalize_blocks(blocks), metadata={"format": "docx"})


def loader_for_extension(extension: str) -> DocumentLoader:
    extension = extension.lower().lstrip(".")
    if extension == "pdf":
        return PDFLoader()
    if extension == "docx":
        return DOCXLoader()
    if extension == "txt":
        return TXTLoader()
    raise ValueError(f"Unsupported document type: {extension}")

