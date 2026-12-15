"""salario y ciudad de la vacante, y costo de vida por ciudad

Revision ID: c3e5a7b9d1f2
Revises: b2d4f6a8c0e1
"""

import sqlalchemy as sa
from alembic import op

revision = "c3e5a7b9d1f2"
down_revision = "b2d4f6a8c0e1"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column("postulaciones", sa.Column("salario", sa.Integer(), nullable=True))
    op.add_column("postulaciones", sa.Column("ciudad", sa.String(length=120), nullable=True))
    op.create_table(
        "ciudades",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("nombre", sa.String(length=120), nullable=False, unique=True),
        sa.Column("costo_mensual", sa.Integer(), nullable=True),
    )


def downgrade():
    raise RuntimeError("Esta migración no se deshace")
