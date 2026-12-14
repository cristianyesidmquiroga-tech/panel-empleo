from flask import render_template

from app.modulos.panel import bp
from app.modulos.postulaciones.modelos import ESTADOS


@bp.get("/")
def inicio():
    return render_template("panel/inicio.html", estados=ESTADOS)
