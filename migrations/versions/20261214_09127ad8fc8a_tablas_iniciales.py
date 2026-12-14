"""tablas iniciales

Revision ID: 09127ad8fc8a
Revises:
"""

import sqlalchemy as sa
from alembic import op

revision = "09127ad8fc8a"
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "empresas",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("nombre", sa.String(length=200), nullable=False),
        sa.Column("pais", sa.String(length=120), nullable=True),
        sa.Column("dedica", sa.Text(), nullable=True),
        sa.Column("portal", sa.String(length=500), nullable=True),
        sa.Column("notas", sa.Text(), nullable=True),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("nombre"),
    )
    op.create_table(
        "contactos",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("empresa_id", sa.Integer(), nullable=False),
        sa.Column("nombre", sa.String(length=200), nullable=False),
        sa.Column("cargo", sa.String(length=200), nullable=True),
        sa.Column("perfil", sa.String(length=500), nullable=True),
        sa.ForeignKeyConstraint(
            ["empresa_id"],
            ["empresas.id"],
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_table(
        "postulaciones",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("empresa_id", sa.Integer(), nullable=False),
        sa.Column("canal", sa.String(length=20), nullable=False),
        sa.Column("destino", sa.String(length=500), nullable=True),
        sa.Column("estado", sa.String(length=20), nullable=False),
        sa.Column("fecha_envio", sa.Date(), nullable=True),
        sa.Column("proximo_seguimiento", sa.Date(), nullable=True),
        sa.Column("notas", sa.Text(), nullable=True),
        sa.Column("creado", sa.DateTime(), server_default=sa.text("(CURRENT_TIMESTAMP)"), nullable=False),
        sa.CheckConstraint("canal IN ('correo', 'portal', 'linkedin', 'otro')", name="canal_valido"),
        sa.CheckConstraint(
            "estado IN ('preparada', 'enviada', 'vista', 'respuesta', 'entrevista', 'rechazada', 'oferta', 'descartada')",
            name="estado_valido",
        ),
        sa.ForeignKeyConstraint(
            ["empresa_id"],
            ["empresas.id"],
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_table(
        "eventos",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("postulacion_id", sa.Integer(), nullable=False),
        sa.Column("fecha", sa.DateTime(), server_default=sa.text("(CURRENT_TIMESTAMP)"), nullable=False),
        sa.Column("tipo", sa.String(length=40), nullable=False),
        sa.Column("detalle", sa.Text(), nullable=False),
        sa.ForeignKeyConstraint(
            ["postulacion_id"],
            ["postulaciones.id"],
        ),
        sa.PrimaryKeyConstraint("id"),
    )


def downgrade():
    # Regla del proyecto: nunca se borran tablas con datos
    raise RuntimeError("Esta migración no se deshace")
