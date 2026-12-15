import json
from datetime import date, datetime, time, timedelta
from pathlib import Path

from sqlalchemy import select

from app.extensiones import Sesion
from app.modulos.postulaciones import duplicados, servicio
from app.modulos.postulaciones.modelos import Evento, Postulacion

DIAS_SEGUIMIENTO = 8
AVANCE = ("preparada", "enviada", "vista", "respuesta", "entrevista", "oferta")


def importar(ruta):
    cuenta = {"nuevas": 0, "actualizadas": 0, "ya_estaban": 0}
    for item in json.loads(Path(ruta).read_text(encoding="utf-8")):
        cuenta[registrar(item)] += 1
    Sesion.commit()
    return cuenta


def registrar(item):
    hilo = item["gmail_hilo"]
    if Sesion.scalar(select(Evento).where(Evento.gmail_hilo == hilo)):
        return "ya_estaban"
    postulacion = _existente(item)
    if postulacion is None:
        creada = servicio.crear({**item, "forzar": True, "proximo_seguimiento": _seguimiento(item)})
        postulacion = Sesion.get(Postulacion, creada["id"])
        for evento in postulacion.eventos:
            evento.fecha = _momento(item)
        resultado = "nuevas"
    else:
        _actualizar(postulacion, item)
        resultado = "actualizadas"
    Sesion.add(
        Evento(
            postulacion=postulacion,
            tipo=item.get("tipo_evento", "correo"),
            detalle=item["evento"],
            fecha=_momento(item),
            gmail_hilo=hilo,
        )
    )
    Sesion.flush()
    return resultado


def _existente(item):
    if item.get("postulacion_id"):
        return Sesion.get(Postulacion, item["postulacion_id"])
    for c in duplicados.buscar(item["empresa"], item.get("cargo"), item.get("enlace_oferta"), item.get("destino")):
        p = Sesion.get(Postulacion, c["id"])
        if c["motivo"] == "misma_oferta" or (
            c["motivo"] == "misma_empresa" and p.estado == "preparada" and not p.cargo
        ):
            return p
    return None


def _actualizar(p, item):
    era_preparada = p.estado == "preparada"
    nuevo = item.get("estado", "enviada")
    sube = nuevo in AVANCE and p.estado in AVANCE and AVANCE.index(nuevo) > AVANCE.index(p.estado)
    if sube or nuevo == "rechazada":
        Sesion.add(Evento(postulacion=p, tipo="estado", detalle=f"{p.estado} → {nuevo}", fecha=_momento(item)))
        p.estado = nuevo
    if era_preparada and p.estado != "preparada":
        p.canal = item.get("canal", p.canal)
        p.destino = item.get("destino") or p.destino
        p.fecha_envio = date.fromisoformat(item["fecha_envio"])
    for campo in ("cargo", "enlace_oferta", "ciudad"):
        if item.get(campo) and not getattr(p, campo):
            setattr(p, campo, item[campo])
    if item.get("salario") and p.salario is None:
        p.salario = servicio.salario_en_pesos(item["salario"])
    if item.get("proximo_seguimiento"):
        p.proximo_seguimiento = date.fromisoformat(item["proximo_seguimiento"])
    elif p.estado in servicio.CERRADOS:
        p.proximo_seguimiento = None
    elif not p.proximo_seguimiento and p.estado in ("enviada", "vista"):
        p.proximo_seguimiento = _fecha(_seguimiento({**item, "canal": p.canal}))


def _momento(item):
    return datetime.combine(date.fromisoformat(item.get("fecha_evento") or item["fecha_envio"]), time(12))


def _seguimiento(item):
    # A un portal no se le puede escribir de nuevo; solo los correos llevan seguimiento automático
    if item.get("proximo_seguimiento") or item.get("canal") != "correo":
        return item.get("proximo_seguimiento")
    return (date.fromisoformat(item["fecha_envio"]) + timedelta(days=DIAS_SEGUIMIENTO)).isoformat()


def _fecha(valor):
    return date.fromisoformat(valor) if valor else None
