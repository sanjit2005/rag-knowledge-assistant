"""switch embeddings to ollama 768 dimensions

Revision ID: 0002_ollama_768_embeddings
Revises: 0001_initial
Create Date: 2026-08-16
"""
from alembic import op
import sqlalchemy as sa

revision = "0002_ollama_768_embeddings"
down_revision = "0001_initial"
branch_labels = None
depends_on = None


def upgrade() -> None:
    connection = op.get_bind()
    embedded_chunks = connection.execute(
        sa.text("SELECT COUNT(*) FROM document_chunks WHERE embedding IS NOT NULL")
    ).scalar_one()
    if embedded_chunks:
        raise RuntimeError(
            "Cannot migrate document_chunks.embedding from vector(1536) to vector(768) while "
            f"{embedded_chunks} embedded chunks exist. Delete and re-ingest documents, or reset the "
            "development database volume intentionally, then rerun migrations."
        )

    op.execute("DROP INDEX IF EXISTS ix_chunks_embedding")
    op.execute("ALTER TABLE document_chunks ALTER COLUMN embedding TYPE vector(768)")
    op.execute(
        "CREATE INDEX IF NOT EXISTS ix_chunks_embedding "
        "ON document_chunks USING ivfflat (embedding vector_cosine_ops) WITH (lists = 100)"
    )


def downgrade() -> None:
    connection = op.get_bind()
    embedded_chunks = connection.execute(
        sa.text("SELECT COUNT(*) FROM document_chunks WHERE embedding IS NOT NULL")
    ).scalar_one()
    if embedded_chunks:
        raise RuntimeError(
            "Cannot downgrade document_chunks.embedding from vector(768) to vector(1536) while "
            f"{embedded_chunks} embedded chunks exist. Delete and re-ingest documents, or restore a "
            "database backup intentionally, then rerun migrations."
        )

    op.execute("DROP INDEX IF EXISTS ix_chunks_embedding")
    op.execute("ALTER TABLE document_chunks ALTER COLUMN embedding TYPE vector(1536)")
    op.execute(
        "CREATE INDEX IF NOT EXISTS ix_chunks_embedding "
        "ON document_chunks USING ivfflat (embedding vector_cosine_ops) WITH (lists = 100)"
    )
