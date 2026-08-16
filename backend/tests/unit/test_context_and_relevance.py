from app.services.generation.context import ContextBuilder
from app.services.retrieval.relevance import RelevanceValidator
from app.services.retrieval.types import RetrievedChunk


def chunk(score: float = 0.8) -> RetrievedChunk:
    return RetrievedChunk(
        chunk_id="chunk-1",
        document_id="doc-1",
        document_name="Handbook.pdf",
        text="Employees receive 20 days of annual leave.",
        page_number=12,
        section="Annual Leave",
        score=score,
        metadata={},
    )


def test_context_builder_keeps_source_metadata() -> None:
    context = ContextBuilder(max_chars=1000).build([chunk()])

    assert "SOURCE 1" in context.text
    assert "Handbook.pdf" in context.text
    assert context.sources[0].page_number == 12


def test_relevance_validator_rejects_empty_or_low_scores() -> None:
    validator = RelevanceValidator(threshold=0.5)

    assert not validator.has_sufficient_context([])
    assert not validator.has_sufficient_context([chunk(score=0.1)])
    assert validator.has_sufficient_context([chunk(score=0.7)])

