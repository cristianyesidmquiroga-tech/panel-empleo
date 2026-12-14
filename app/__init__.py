from flask import Flask, abort, request

from app import config
from app.extensiones import crear_motor, iniciar

HOSTS_LOCALES = {"127.0.0.1", "localhost"}


def create_app(ajustes=None):
    app = Flask(__name__)
    app.config.update(config.cargar() if ajustes is None else ajustes)
    iniciar(app, app.config.get("MOTOR") or crear_motor(app.config["DATABASE_URL"]))

    from app.errores import registrar as registrar_errores
    from app.modulos.panel import bp as panel_bp
    from app.modulos.postulaciones import bp as postulaciones_bp

    app.register_blueprint(panel_bp)
    app.register_blueprint(postulaciones_bp, url_prefix="/api")
    registrar_errores(app)
    app.before_request(_solo_local)
    app.after_request(_cabeceras)

    from app.cli import grupo

    app.cli.add_command(grupo)
    return app


def _solo_local():
    # Evita que una página web abierta en el navegador use el panel (DNS rebinding y CSRF)
    if request.host.split(":")[0] not in HOSTS_LOCALES:
        abort(403)
    if request.method in ("POST", "PATCH", "PUT", "DELETE"):
        origen = request.headers.get("Origin")
        if origen and origen.split("//")[-1].split(":")[0] not in HOSTS_LOCALES:
            abort(403)
        if not request.is_json:
            abort(415)


def _cabeceras(respuesta):
    respuesta.headers["Content-Security-Policy"] = (
        "default-src 'self'; img-src 'self' data:; object-src 'none'; base-uri 'none'; frame-ancestors 'none'"
    )
    respuesta.headers["X-Content-Type-Options"] = "nosniff"
    respuesta.headers["Referrer-Policy"] = "no-referrer"
    respuesta.headers["Permissions-Policy"] = "camera=(), microphone=(), geolocation=()"
    return respuesta
