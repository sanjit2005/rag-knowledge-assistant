from typing import Annotated

from fastapi import APIRouter, Depends, File, UploadFile, status
from sqlalchemy.orm import Session

from app.core.errors import AppError, to_http_exception
from app.db.session import get_db
from app.models.user import User
from app.schemas.document import DocumentResponse
from app.services.auth.dependencies import get_current_user
from app.services.documents.service import DocumentService

router = APIRouter(prefix="/api/documents", tags=["documents"])
upload_file = File(...)


@router.post("", response_model=DocumentResponse, status_code=status.HTTP_201_CREATED)
def upload_document(
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
    file: UploadFile = upload_file,
) -> DocumentResponse:
    try:
        return DocumentService(db).create_document(current_user, file)
    except AppError as exc:
        raise to_http_exception(exc) from exc


@router.get("", response_model=list[DocumentResponse])
def list_documents(
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> list[DocumentResponse]:
    return DocumentService(db).list_documents(current_user)


@router.get("/{document_id}", response_model=DocumentResponse)
def get_document(
    document_id: str,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> DocumentResponse:
    try:
        return DocumentService(db).get_document(current_user, document_id)
    except AppError as exc:
        raise to_http_exception(exc) from exc


@router.delete("/{document_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_document(
    document_id: str,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> None:
    try:
        DocumentService(db).delete_document(current_user, document_id)
    except AppError as exc:
        raise to_http_exception(exc) from exc
