from flask import Blueprint

bp = Blueprint("panel", __name__)

from app.modulos.panel import rutas  # noqa: E402,F401  registra las rutas
