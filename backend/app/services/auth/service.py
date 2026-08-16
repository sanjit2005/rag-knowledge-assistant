from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.errors import ValidationError
from app.core.security import create_access_token, hash_password, verify_password
from app.models.user import User


class AuthService:
    def __init__(self, db: Session):
        self.db = db

    def register(self, email: str, password: str) -> tuple[User, str]:
        normalized = email.lower()
        existing = self.db.scalar(select(User).where(User.email == normalized))
        if existing:
            raise ValidationError("An account with this email already exists.")
        user = User(email=normalized, password_hash=hash_password(password))
        self.db.add(user)
        self.db.commit()
        self.db.refresh(user)
        return user, create_access_token(user.id)

    def login(self, email: str, password: str) -> tuple[User, str]:
        user = self.db.scalar(select(User).where(User.email == email.lower()))
        if user is None or not verify_password(password, user.password_hash):
            raise ValidationError("Invalid email or password.")
        return user, create_access_token(user.id)

