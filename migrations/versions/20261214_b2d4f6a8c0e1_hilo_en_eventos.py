"""hilo de Gmail en cada evento

Revision ID: b2d4f6a8c0e1
Revises: a1c3e5f7b9d2
"""

import sqlalchemy as sa
from alembic import op

revision = "b2d4f6a8c0e1"
down_revision = "a1c3e5f7b9d2"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column("eventos", sa.Column("gmail_hilo", sa.String(length=40), nullable=True))
    op.create_index("ix_eventos_gmail_hilo", "eventos", ["gmail_hilo"])


def downgrade():
    raise RuntimeError("Esta migración no se deshace")
