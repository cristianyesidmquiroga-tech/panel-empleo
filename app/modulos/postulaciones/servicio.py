from datetime import date

from sqlalchemy import func, or_, select
from sqlalchemy.orm import selectinload

from app.comun.errores import DatoInvalido, Duplicada, NoExiste
from app.extensiones import Sesion
from app.modulos.postulaciones import duplicados
from app.modulos.postulaciones.modelos import CANALES, ESTADOS, Ciudad, Empresa, Evento, Postulacion

CERRADOS = ("rechazada", "oferta", "descartada")
EDITABLES = (
    "estado",
    "notas",
    "proximo_seguimiento",
    "fecha_envio",
    "destino",
    "cargo",
    "enlace_oferta",
    "salario",
    "ciudad",
)
TEXTOS = {"notas": 5000, "destino": 500, "cargo": 300, "enlace_oferta": 500, "ciudad": 120}
SALARIO_MAXIMO = 100_000_000
TIPOS_EVENTO = ("nota", "correo", "llamada", "entrevista", "respuesta", "seguimiento")


def listar(estado=None, texto=None):
    consulta = select(Postulacion).join(Postulacion.empresa).options(selectinload(Postulacion.empresa))
    if estado:
        consulta = consulta.where(Postulacion.estado == _estado(estado))
    if texto:
        patron = f"%{texto.strip()[:100]}%"
        consulta = consulta.where(
            or_(
                Empresa.nombre.ilike(patron),
                Postulacion.destino.ilike(patron),
                Postulacion.cargo.ilike(patron),
                Postulacion.notas.ilike(patron),
            )
        )
    consulta = consulta.order_by(
        Postulacion.proximo_seguimiento.is_(None),
        Postulacion.proximo_seguimiento,
        Postulacion.fecha_envio.desc(),
        Empresa.nombre,
    )
    costos = _costos()
    return [_resumen(p, costos) for p in Sesion.scalars(consulta)]


def ver(pid):
    return _detalle(_buscar(pid))


def crear(datos):
    nombre = _texto(datos.get("empresa"), 200)
    if not nombre:
        raise DatoInvalido("Escribe el nombre de la empresa")
    canal = datos.get("canal") or "correo"
    if canal not in CANALES:
        raise DatoInvalido("Canal no válido")
    textos = {campo: _texto(datos.get(campo), maximo) for campo, maximo in TEXTOS.items()}
    if not datos.get("forzar"):
        _revisar_repetidas(nombre, textos)
    empresa = obtener_empresa(nombre, pais=_texto(datos.get("pais"), 120))
    postulacion = Postulacion(
        empresa=empresa,
        canal=canal,
        estado=_estado(datos.get("estado") or "preparada"),
        gmail_hilo=_texto(datos.get("gmail_hilo"), 40),
        salario=salario_en_pesos(datos.get("salario")),
        **textos,
    )
    if postulacion.estado != "preparada":
        postulacion.fecha_envio = _fecha(datos.get("fecha_envio")) or date.today()
    postulacion.proximo_seguimiento = _fecha(datos.get("proximo_seguimiento"))
    Sesion.add(postulacion)
    Sesion.add(Evento(postulacion=postulacion, tipo="estado", detalle=f"Creada como {postulacion.estado}"))
    Sesion.commit()
    return _detalle(postulacion)


def repetidas(datos):
    return duplicados.buscar(datos.get("empresa"), datos.get("cargo"), datos.get("enlace_oferta"), datos.get("destino"))


def _revisar_repetidas(nombre, textos):
    coincidencias = duplicados.buscar(nombre, textos["cargo"], textos["enlace_oferta"], textos["destino"])
    if not coincidencias:
        return
    if coincidencias[0]["motivo"] == "misma_oferta":
        raise Duplicada("Ya tienes esta misma oferta en el panel", coincidencias)
    raise Duplicada("Ya tienes postulaciones con esta empresa o este correo", coincidencias)


def editar(pid, datos):
    postulacion = _buscar(pid)
    cambios = {k: datos[k] for k in EDITABLES if k in datos}
    if not cambios:
        raise DatoInvalido("No hay nada que cambiar")
    anterior = postulacion.estado
    if "estado" in cambios:
        postulacion.estado = _estado(cambios["estado"])
        if postulacion.estado == "enviada" and not postulacion.fecha_envio:
            postulacion.fecha_envio = date.today()
    for campo, maximo in TEXTOS.items():
        if campo in cambios:
            setattr(postulacion, campo, _texto(cambios[campo], maximo))
    if "salario" in cambios:
        postulacion.salario = salario_en_pesos(cambios["salario"])
    for campo in ("proximo_seguimiento", "fecha_envio"):
        if campo in cambios:
            setattr(postulacion, campo, _fecha(cambios[campo]))
    if postulacion.estado in CERRADOS and "proximo_seguimiento" not in cambios:
        postulacion.proximo_seguimiento = None
    if postulacion.estado != anterior:
        Sesion.add(Evento(postulacion=postulacion, tipo="estado", detalle=f"{anterior} → {postulacion.estado}"))
    Sesion.commit()
    return _detalle(postulacion)


def agregar_evento(pid, datos):
    postulacion = _buscar(pid)
    tipo = datos.get("tipo") or "nota"
    if tipo not in TIPOS_EVENTO:
        raise DatoInvalido("Tipo de evento no válido")
    detalle = _texto(datos.get("detalle"), 5000)
    if not detalle:
        raise DatoInvalido("Escribe qué pasó")
    Sesion.add(Evento(postulacion=postulacion, tipo=tipo, detalle=detalle))
    Sesion.commit()
    return _detalle(postulacion)


def resumen(hoy=None):
    hoy = hoy or date.today()
    por_estado = dict(Sesion.execute(select(Postulacion.estado, func.count()).group_by(Postulacion.estado)).all())
    vencidos = Sesion.scalar(
        select(func.count())
        .select_from(Postulacion)
        .where(Postulacion.proximo_seguimiento <= hoy, Postulacion.estado.not_in(CERRADOS))
    )
    return {
        "total": sum(por_estado.values()),
        "por_estado": {e: por_estado.get(e, 0) for e in ESTADOS},
        "seguimientos_hoy": vencidos,
        "hoy": hoy.isoformat(),
    }


def listar_ciudades():
    return [
        {"nombre": c.nombre, "costo_mensual": c.costo_mensual}
        for c in Sesion.scalars(select(Ciudad).order_by(Ciudad.nombre))
    ]


def guardar_ciudad(datos):
    nombre = _texto(datos.get("nombre"), 120)
    if not nombre:
        raise DatoInvalido("Escribe el nombre de la ciudad")
    ciudad = Sesion.scalar(select(Ciudad).where(func.lower(Ciudad.nombre) == nombre.lower()))
    if not ciudad:
        ciudad = Ciudad(nombre=nombre)
        Sesion.add(ciudad)
    ciudad.costo_mensual = salario_en_pesos(datos.get("costo_mensual"))
    Sesion.commit()
    return listar_ciudades()


def obtener_empresa(nombre, **datos):
    empresa = duplicados.empresa_igual(nombre)
    if not empresa:
        empresa = Empresa(nombre=nombre)
        Sesion.add(empresa)
    for campo, valor in datos.items():
        if valor and not getattr(empresa, campo):
            setattr(empresa, campo, valor)
    return empresa


def _buscar(pid):
    postulacion = Sesion.get(Postulacion, pid)
    if not postulacion:
        raise NoExiste("Esa postulación no existe")
    return postulacion


def _estado(valor):
    if valor not in ESTADOS:
        raise DatoInvalido("Estado no válido")
    return valor


def _fecha(valor):
    if not valor:
        return None
    try:
        return date.fromisoformat(str(valor))
    except ValueError as error:
        raise DatoInvalido("La fecha debe tener el formato AAAA-MM-DD") from error


def _texto(valor, maximo):
    if valor is None:
        return None
    if not isinstance(valor, str):
        raise DatoInvalido("Texto no válido")
    return valor.strip()[:maximo] or None


def salario_en_pesos(valor):
    if valor in (None, ""):
        return None
    if isinstance(valor, bool) or not isinstance(valor, (int, str)):
        raise DatoInvalido("El salario debe ser un número de pesos")
    limpio = str(valor).replace(".", "").replace(",", "").replace("$", "").strip()
    if not limpio.isdigit() or int(limpio) > SALARIO_MAXIMO:
        raise DatoInvalido("El salario debe ser un número de pesos al mes, sin decimales")
    return int(limpio)


def _costos():
    return {c.nombre.lower(): c.costo_mensual for c in Sesion.scalars(select(Ciudad))}


def _resumen(p, costos=None):
    costos = _costos() if costos is None else costos
    costo = costos.get(p.ciudad.lower()) if p.ciudad else None
    queda = p.salario - costo if p.salario is not None and costo is not None else None
    return {
        "id": p.id,
        "empresa": p.empresa.nombre,
        "pais": p.empresa.pais,
        "canal": p.canal,
        "destino": p.destino,
        "cargo": p.cargo,
        "enlace_oferta": p.enlace_oferta,
        "estado": p.estado,
        "notas": p.notas,
        "fecha_envio": _iso(p.fecha_envio),
        "proximo_seguimiento": _iso(p.proximo_seguimiento),
        "salario": p.salario,
        "ciudad": p.ciudad,
        "costo_ciudad": costo,
        "le_queda": queda,
    }


def _detalle(p):
    datos = _resumen(p)
    e = p.empresa
    datos["empresa_info"] = {"dedica": e.dedica, "portal": e.portal, "notas": e.notas}
    datos["contactos"] = [{"nombre": c.nombre, "cargo": c.cargo, "perfil": c.perfil} for c in e.contactos]
    datos["eventos"] = [{"fecha": _iso(v.fecha), "tipo": v.tipo, "detalle": v.detalle} for v in p.eventos]
    return datos


def _iso(valor):
    return (
        valor.isoformat(sep=" ", timespec="minutes")
        if hasattr(valor, "hour")
        else (valor.isoformat() if valor else None)
    )
