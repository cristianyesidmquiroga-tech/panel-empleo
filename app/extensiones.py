from sqlalchemy import create_engine, event
from sqlalchemy.orm import DeclarativeBase, scoped_session, sessionmaker

Sesion = scoped_session(sessionmaker(expire_on_commit=False))


class Base(DeclarativeBase):
    pass


def crear_motor(url):
    motor = create_engine(url)
    if url.startswith("sqlite"):
        # pysqlite maneja mal BEGIN/SAVEPOINT; así las pruebas pueden deshacer todo
        @event.listens_for(motor, "connect")
        def _conectar(conexion, _registro):
            conexion.isolation_level = None
            conexion.execute("PRAGMA foreign_keys = ON")

        @event.listens_for(motor, "begin")
        def _empezar(conexion):
            conexion.exec_driver_sql("BEGIN")

    return motor


def iniciar(app, motor):
    app.extensions["motor"] = motor
    Sesion.configure(bind=motor)
    app.teardown_appcontext(lambda _error: Sesion.remove())
