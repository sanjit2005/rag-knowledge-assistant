from app.services.ingestion.normalizer import normalize_text


def test_normalize_whitespace_and_line_wraps() -> None:
    text = "This is a wrapped\nline with  extra spaces.\n\n\nNext paragraph."

    assert normalize_text(text) == "This is a wrapped line with extra spaces.\n\nNext paragraph."


def test_preserve_meaningful_hyphenation_fix() -> None:
    assert normalize_text("carry-\nforward") == "carryforward"

