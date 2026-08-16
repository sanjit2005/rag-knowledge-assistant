from typing import Annotated

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.errors import AppError, to_http_exception
from app.db.session import get_db
from app.models.user import User
from app.schemas.conversation import (
    AnswerResponse,
    ConversationCreate,
    ConversationResponse,
    MessageCreate,
    MessageResponse,
)
from app.services.auth.dependencies import get_current_user
from app.services.conversations.service import ConversationService, message_to_schema

router = APIRouter(prefix="/api/conversations", tags=["conversations"])


@router.post("", response_model=ConversationResponse, status_code=status.HTTP_201_CREATED)
def create_conversation(
    payload: ConversationCreate,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> ConversationResponse:
    return ConversationService(db).create_conversation(current_user, payload.title)


@router.get("", response_model=list[ConversationResponse])
def list_conversations(
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> list[ConversationResponse]:
    return ConversationService(db).list_conversations(current_user)


@router.get("/{conversation_id}", response_model=ConversationResponse)
def get_conversation(
    conversation_id: str,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> ConversationResponse:
    try:
        return ConversationService(db).get_conversation(current_user, conversation_id)
    except AppError as exc:
        raise to_http_exception(exc) from exc


@router.delete("/{conversation_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_conversation(
    conversation_id: str,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> None:
    try:
        ConversationService(db).delete_conversation(current_user, conversation_id)
    except AppError as exc:
        raise to_http_exception(exc) from exc


@router.get("/{conversation_id}/messages", response_model=list[MessageResponse])
def list_messages(
    conversation_id: str,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> list[MessageResponse]:
    try:
        return [message_to_schema(message) for message in ConversationService(db).list_messages(current_user, conversation_id)]
    except AppError as exc:
        raise to_http_exception(exc) from exc


@router.post("/{conversation_id}/messages", response_model=AnswerResponse, status_code=status.HTTP_201_CREATED)
def send_message(
    conversation_id: str,
    payload: MessageCreate,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> AnswerResponse:
    try:
        message = ConversationService(db).answer(current_user, conversation_id, payload.content)
        response = message_to_schema(message)
        return AnswerResponse(message=response, answer=response.content, sources=response.sources)
    except AppError as exc:
        raise to_http_exception(exc) from exc

