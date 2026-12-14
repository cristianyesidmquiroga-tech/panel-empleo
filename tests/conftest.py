import pytest
from alembic import command
from alembic.config import Config

import config
from app import create_app
from app.extensiones import Sesion, crear_motor


@pytest.fixture(scope="session")
def motor():
    url = config.url_pruebas()
    ajustes = Config(str(config.RAIZ / "migrations" / "alembic.ini"))
    ajustes.set_main_option("sqlalchemy.url", url)
    command.upgrade(ajustes, "head")
    return crear_motor(url)


@pytest.fixture(scope="session")
def app(motor):
    return create_app({"TESTING": True, "DATABASE_URL": str(motor.url), "MOTOR": motor})


@pytest.fixture(autouse=True)
def transaccion(motor, app):
    # Cada prueba corre dentro de una transacción que se deshace al final; la base de pruebas nunca se vacía
    conexion = motor.connect()
    externa = conexion.begin()
    Sesion.remove()
    Sesion.configure(bind=conexion, join_transaction_mode="create_savepoint")
    yield
    Sesion.remove()
    externa.rollback()
    conexion.close()
    Sesion.configure(bind=motor)


@pytest.fixture
def cliente(app):
    return app.test_client()


@pytest.fixture
def crear(cliente):
    def _crear(**datos):
        empresa = datos.get("empresa", "Empresa Inventada SAS")
        destino = f"rrhh@{empresa.split()[0].lower()}.test"
        cuerpo = {"empresa": empresa, "canal": "correo", "destino": destino, **datos}
        respuesta = cliente.post("/api/postulaciones", json=cuerpo)
        assert respuesta.status_code == 201, respuesta.json
        return respuesta.json

    return _crear
