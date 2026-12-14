import re
import unicodedata

from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.extensiones import Sesion
from app.modulos.postulaciones.modelos import Empresa, Postulacion

SUFIJOS = re.compile(r"\b(s\.?\s?a\.?\s?s|sas|s\.?\s?a|ltda|s\.?\s?l|sl|inc|llc|bic|colombia|latam)\b\.?")


def clave(texto):
    if not texto:
        return ""
    sin_tildes = unicodedata.normalize("NFKD", texto.lower()).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]", "", SUFIJOS.sub(" ", re.sub(r"\(.*?\)", " ", sin_tildes)))


def empresa_igual(nombre):
    buscada = clave(nombre)
    if not buscada:
        return None
    for empresa in Sesion.scalars(select(Empresa)):
        if clave(empresa.nombre) == buscada:
            return empresa
    return None


def buscar(empresa=None, cargo=None, enlace=None, destino=None, excluir=None):
    """Postulaciones que se parecen a la que se quiere hacer, con el motivo."""
    clave_empresa, clave_cargo = clave(empresa), clave(cargo)
    enlace = (enlace or "").strip().rstrip("/").lower()
    correos = {c.strip().lower() for c in (destino or "").split(",") if "@" in c}
    encontradas = []
    for p in Sesion.scalars(select(Postulacion).options(selectinload(Postulacion.empresa))):
        if p.id == excluir:
            continue
        motivo = _motivo(p, clave_empresa, clave_cargo, enlace, correos)
        if motivo:
            encontradas.append(
                {
                    "id": p.id,
                    "empresa": p.empresa.nombre,
                    "cargo": p.cargo,
                    "estado": p.estado,
                    "fecha_envio": p.fecha_envio.isoformat() if p.fecha_envio else None,
                    "motivo": motivo,
                }
            )
    return sorted(encontradas, key=lambda c: c["motivo"] != "misma_oferta")


def _motivo(p, clave_empresa, clave_cargo, enlace, correos):
    if enlace and (p.enlace_oferta or "").strip().rstrip("/").lower() == enlace:
        return "misma_oferta"
    otra = clave(p.empresa.nombre)
    misma = bool(clave_empresa) and (
        otra == clave_empresa
        or (min(len(otra), len(clave_empresa)) >= 5 and (otra in clave_empresa or clave_empresa in otra))
    )
    if misma and clave_cargo and clave(p.cargo) == clave_cargo:
        return "misma_oferta"
    if correos and correos & {c.strip().lower() for c in (p.destino or "").split(",")}:
        return "mismo_correo"
    return "misma_empresa" if misma else None
