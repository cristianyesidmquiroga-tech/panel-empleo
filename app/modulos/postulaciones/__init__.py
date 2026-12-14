from flask import Blueprint

bp = Blueprint("postulaciones", __name__)

from app.modulos.postulaciones import rutas  # noqa: E402,F401  registra las rutas
