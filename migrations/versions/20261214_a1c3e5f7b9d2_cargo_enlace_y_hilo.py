"""cargo, enlace de la oferta e hilo de Gmail

Revision ID: a1c3e5f7b9d2
Revises: 09127ad8fc8a
"""

import sqlalchemy as sa
from alembic import op

revision = "a1c3e5f7b9d2"
down_revision = "09127ad8fc8a"
branch_labels = None
depends_on = None


def upgrade():
    # ADD COLUMN directo: en SQLite el modo batch copiaría y borraría la tabla
    op.add_column("postulaciones", sa.Column("cargo", sa.String(length=300), nullable=True))
    op.add_column("postulaciones", sa.Column("enlace_oferta", sa.String(length=500), nullable=True))
    op.add_column("postulaciones", sa.Column("gmail_hilo", sa.String(length=40), nullable=True))
    op.create_index("ix_postulaciones_gmail_hilo", "postulaciones", ["gmail_hilo"], unique=True)


def downgrade():
    raise RuntimeError("Esta migración no se deshace")
