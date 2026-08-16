import re

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.core.config import settings
from app.core.errors import ExternalServiceError, NotFoundError
from app.models.message import Conversation, Message, MessageSource
from app.models.user import User
from app.schemas.conversation import MessageResponse, SourceResponse
from app.services.embeddings.service import EmbeddingService, OllamaEmbeddingService
from app.services.generation.context import ContextBuilder
from app.services.generation.service import GenerationService, OllamaGenerationService
from app.services.retrieval.relevance import RelevanceValidator
from app.services.retrieval.reranker import PassthroughRerankingService, RerankingService
from app.services.retrieval.service import RetrievalService


class ConversationService:
    def __init__(
        self,
        db: Session,
        embedding_service: EmbeddingService | None = None,
        generation_service: GenerationService | None = None,
        reranker: RerankingService | None = None,
    ):
        self.db = db
        self.embedding_service = embedding_service or OllamaEmbeddingService()
        self.generation_service = generation_service or OllamaGenerationService()
        self.reranker = reranker or PassthroughRerankingService()

    def create_conversation(self, user: User, title: str) -> Conversation:
        conversation = Conversation(user_id=user.id, title=title)
        self.db.add(conversation)
        self.db.commit()
        self.db.refresh(conversation)
        return conversation

    def list_conversations(self, user: User) -> list[Conversation]:
        return list(self.db.scalars(select(Conversation).where(Conversation.user_id == user.id).order_by(Conversation.updated_at.desc())))

    def get_conversation(self, user: User, conversation_id: str) -> Conversation:
        conversation = self.db.scalar(select(Conversation).where(Conversation.id == conversation_id, Conversation.user_id == user.id))
        if conversation is None:
            raise NotFoundError("Conversation not found.")
        return conversation

    def delete_conversation(self, user: User, conversation_id: str) -> None:
        conversation = self.get_conversation(user, conversation_id)
        self.db.delete(conversation)
        self.db.commit()

    def list_messages(self, user: User, conversation_id: str) -> list[Message]:
        conversation = self.get_conversation(user, conversation_id)
        return list(
            self.db.scalars(
                select(Message)
                .options(selectinload(Message.sources).selectinload(MessageSource.chunk))
                .where(Message.conversation_id == conversation.id)
                .order_by(Message.created_at)
            )
        )

    def answer(self, user: User, conversation_id: str, content: str) -> Message:
        conversation = self.get_conversation(user, conversation_id)
        history_messages = self.list_messages(user, conversation_id)[-10:]
        history = [{"role": msg.role, "content": msg.content} for msg in history_messages]

        user_message = Message(conversation_id=conversation.id, role="user", content=content)
        self.db.add(user_message)
        self.db.commit()

        retrieval_query = self.generation_service.rewrite_query(content, history)
        retrieval = RetrievalService(self.db, self.embedding_service)
        retrieved = retrieval.retrieve(user.id, retrieval_query, settings.retrieval_top_k)
        reranked = self.reranker.rerank(retrieval_query, retrieved, settings.rerank_top_k)
        context = ContextBuilder().build(reranked)
        validator = RelevanceValidator(settings.relevance_threshold)
        if not validator.has_sufficient_context(context.sources):
            answer_text = "I couldn't find enough information in the provided documents to answer that."
            context_sources = []
        else:
            try:
                answer_text = self.generation_service.generate_answer(content, context.text, history)
            except ExternalServiceError:
                answer_text = build_extractive_answer(content, context.text)
            context_sources = context.sources

        assistant = Message(conversation_id=conversation.id, role="assistant", content=answer_text)
        self.db.add(assistant)
        self.db.flush()
        for source in context_sources:
            self.db.add(
                MessageSource(
                    message_id=assistant.id,
                    document_chunk_id=source.chunk_id,
                    document_name=source.document_name,
                    page_number=source.page_number,
                    section=source.section,
                    score=source.score,
                )
            )
        self.db.commit()
        self.db.refresh(assistant)
        return assistant


def source_to_schema(source: MessageSource) -> SourceResponse:
    return SourceResponse(
        document_id=source.chunk.document_id if source.chunk else None,
        document_name=source.document_name,
        page=source.page_number,
        section=source.section,
        chunk_id=source.document_chunk_id,
        score=source.score,
    )


def message_to_schema(message: Message) -> MessageResponse:
    return MessageResponse(
        id=message.id,
        role=message.role,
        content=message.content,
        created_at=message.created_at,
        sources=[source_to_schema(source) for source in message.sources],
    )


def build_extractive_answer(question: str, context: str) -> str:
    query_terms = {
        term
        for term in re.findall(r"[a-z0-9]+", question.lower())
        if len(term) > 3 and term not in {"what", "will", "happen", "your", "documents"}
    }
    best_sentence = ""
    best_lead = ""
    best_source = 1
    best_score = -1
    for index, section in enumerate(context.split("\n---\n"), start=1):
        body = _clean_context_text(section.split("\n\n", 1)[-1])
        lead = _source_lead(body)
        for sentence in re.split(r"(?<=[.!?:])\s+", body):
            sentence = sentence.strip()
            if not sentence:
                continue
            sentence_terms = set(re.findall(r"[a-z0-9]+", sentence.lower()))
            score = len(query_terms & sentence_terms)
            if score > best_score:
                best_sentence = sentence
                best_lead = lead
                best_source = index
                best_score = score

    if not best_sentence:
        return "I found relevant document context, but couldn't extract a concise answer from it."
    if best_lead and best_lead != best_sentence and _has_consequence(best_lead):
        return f"The retrieved document says: {best_lead} This includes: {best_sentence} [SOURCE {best_source}]"
    return f"The retrieved document says: {best_sentence} [SOURCE {best_source}]"


def _clean_context_text(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def _source_lead(text: str) -> str:
    before_numbered_list = re.split(r"\s+\d+\.\s+", text, maxsplit=1)[0].strip()
    if not before_numbered_list:
        return ""
    sentences = [part.strip() for part in re.split(r"(?<=[.!?:])\s+", before_numbered_list) if part.strip()]
    lead = sentences[-1] if sentences else before_numbered_list
    lead = re.sub(r"^[A-Z][A-Z\s]{3,}\s+(?=If\b)", "", lead).strip()
    return lead.rstrip(":") + "." if lead.endswith(":") else lead


def _has_consequence(text: str) -> bool:
    return bool(re.search(r"\b(cancelled|disciplinary|action|case|framed|evaluated|penalty|punish)", text, re.IGNORECASE))
