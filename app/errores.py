from flask import jsonify
from werkzeug.exceptions import HTTPException

from app.comun.errores import DatoInvalido, NoExiste


def registrar(app):
    @app.errorhandler(NoExiste)
    def _no_existe(error):
        return jsonify(error=str(error)), 404

    @app.errorhandler(DatoInvalido)
    def _invalido(error):
        return jsonify(error=str(error)), 422

    @app.errorhandler(HTTPException)
    def _http(error):
        return jsonify(error=error.description), error.code
