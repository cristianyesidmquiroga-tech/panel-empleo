from flask import jsonify, request

from app.comun.errores import DatoInvalido
from app.modulos.postulaciones import bp, servicio


@bp.get("/postulaciones")
def listar():
    return jsonify(servicio.listar(request.args.get("estado"), request.args.get("q")))


@bp.get("/postulaciones/<int:pid>")
def ver(pid):
    return jsonify(servicio.ver(pid))


@bp.post("/postulaciones")
def crear():
    return jsonify(servicio.crear(_cuerpo())), 201


@bp.patch("/postulaciones/<int:pid>")
def editar(pid):
    return jsonify(servicio.editar(pid, _cuerpo()))


@bp.post("/postulaciones/<int:pid>/eventos")
def agregar_evento(pid):
    return jsonify(servicio.agregar_evento(pid, _cuerpo())), 201


@bp.get("/repetidas")
def repetidas():
    return jsonify(servicio.repetidas(request.args))


@bp.get("/resumen")
def resumen():
    return jsonify(servicio.resumen())


@bp.get("/ciudades")
def listar_ciudades():
    return jsonify(servicio.listar_ciudades())


@bp.put("/ciudades")
def guardar_ciudad():
    return jsonify(servicio.guardar_ciudad(_cuerpo()))


def _cuerpo():
    datos = request.get_json(silent=True)
    if not isinstance(datos, dict):
        raise DatoInvalido("El cuerpo debe ser un objeto JSON")
    return datos
