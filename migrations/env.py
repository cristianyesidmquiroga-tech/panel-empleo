from alembic import context

from app import config
from app.extensiones import Base, crear_motor
from app.modulos.postulaciones import modelos  # noqa: F401  registra las tablas

url = context.config.get_main_option("sqlalchemy.url") or config.cargar()["DATABASE_URL"]
conexion_dada = context.config.attributes.get("conexion")


def _correr(conexion):
    context.configure(connection=conexion, target_metadata=Base.metadata, render_as_batch=False)
    with context.begin_transaction():
        context.run_migrations()


if conexion_dada is not None:
    _correr(conexion_dada)
else:
    with crear_motor(url).connect() as conexion:
        _correr(conexion)
