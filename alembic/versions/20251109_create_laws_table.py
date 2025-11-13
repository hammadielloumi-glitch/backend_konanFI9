"""create laws table for legal schema"""
from alembic import op
import sqlalchemy as sa
from pgvector.sqlalchemy import Vector

# =====================================================
# Révision Alembic
# =====================================================
revision = "20251109_create_laws_table"
down_revision = "3de4f71ad3b0"
branch_labels = None
depends_on = None

def upgrade():
    # Activer l’extension pgvector (nécessaire sur tous les environnements)
    op.execute("CREATE EXTENSION IF NOT EXISTS vector;")

    op.create_table(
        "laws",
        sa.Column("id", sa.Integer, primary_key=True, autoincrement=True),
        sa.Column("code_name", sa.String(length=255), nullable=False),
        sa.Column("article_number", sa.String(length=50), nullable=False),
        sa.Column("article_title", sa.Text, nullable=True),
        sa.Column("article_text", sa.Text, nullable=False),
        sa.Column("chapter", sa.String(length=255), nullable=True),
        sa.Column("keywords", sa.ARRAY(sa.Text), nullable=True),
        sa.Column("category", sa.String(length=100), nullable=True),
        sa.Column("date_entry", sa.Date, nullable=True),
        sa.Column("source_url", sa.Text, nullable=True),
        sa.Column("last_update", sa.TIMESTAMP, server_default=sa.func.now()),
        sa.Column("language", sa.String(length=10), server_default="fr"),
        sa.Column("vector_embedding", Vector(1536)),
    )

    # Indexation plein texte + vectorielle
    op.execute(
        "CREATE INDEX IF NOT EXISTS idx_laws_text_search ON laws USING GIN (to_tsvector('french', article_text));"
    )
    op.execute(
        "CREATE INDEX IF NOT EXISTS idx_laws_vector ON laws USING ivfflat (vector_embedding vector_cosine_ops);"
    )

def downgrade():
    op.drop_table("laws")
