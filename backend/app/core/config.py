from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    database_url: str = "postgresql+psycopg://rag:rag_password@localhost:5432/rag"
    jwt_secret: str = Field(default="dev-only-change-me-dev-only-change-me")
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 1440
    ollama_base_url: str | None = None
    ollama_chat_model: str | None = None
    ollama_embedding_model: str | None = None
    ollama_request_timeout: float = 120.0
    embedding_dimensions: int = 768
    max_upload_size: int = 10 * 1024 * 1024
    upload_dir: Path = Path("uploads")
    chunk_size: int = 1200
    chunk_overlap: int = 180
    min_chunk_size: int = 120
    max_chunk_size: int = 1800
    retrieval_top_k: int = 8
    rerank_top_k: int = 5
    relevance_threshold: float = 0.2
    cors_origins: str = "http://localhost:5173"

    model_config = SettingsConfigDict(env_file="../.env", env_file_encoding="utf-8", extra="ignore")

    @property
    def cors_origin_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
