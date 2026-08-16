import re

from app.services.ingestion.types import TextBlock


def normalize_text(text: str) -> str:
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    text = re.sub(r"(?<=\w)-\n(?=\w)", "", text)
    text = re.sub(r"(?<![.!?:;\n])\n(?=[a-z0-9])", " ", text)
    return text.strip()


def normalize_blocks(blocks: list[TextBlock]) -> list[TextBlock]:
    normalized: list[TextBlock] = []
    for block in blocks:
        text = normalize_text(block.text)
        if text:
            normalized.append(
                TextBlock(
                    text=text,
                    page_number=block.page_number,
                    section=block.section,
                    metadata=block.metadata,
                )
            )
    return normalized

