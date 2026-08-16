from datetime import datetime

from pydantic import BaseModel, Field


class ConversationCreate(BaseModel):
    title: str = Field(default="New conversation", min_length=1, max_length=200)


class ConversationResponse(BaseModel):
    id: str
    title: str
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class MessageCreate(BaseModel):
    content: str = Field(min_length=1, max_length=8000)


class SourceResponse(BaseModel):
    document_id: str | None = None
    document_name: str
    page: int | None = None
    section: str | None = None
    chunk_id: str | None = None
    score: float | None = None


class MessageResponse(BaseModel):
    id: str
    role: str
    content: str
    created_at: datetime
    sources: list[SourceResponse] = []


class AnswerResponse(BaseModel):
    message: MessageResponse
    answer: str
    sources: list[SourceResponse]

