import html
import re
import zipfile
from datetime import date, datetime, time, timedelta

from sqlalchemy import select

from app.extensiones import Sesion
from app.modulos.postulaciones.modelos import Contacto, Evento, Postulacion
from app.modulos.postulaciones.servicio import obtener_empresa

MESES = {
    "ene": 1,
    "feb": 2,
    "mar": 3,
    "abr": 4,
    "may": 5,
    "jun": 6,
    "jul": 7,
    "ago": 8,
    "sep": 9,
    "oct": 10,
    "nov": 11,
    "dic": 12,
}
DIAS_SEGUIMIENTO = 8
CORREO = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")


def leer_tablas(ruta):
    xml = zipfile.ZipFile(ruta).read("word/document.xml").decode("utf-8")
    tablas = []
    for tabla in re.findall(r"<w:tbl>.*?</w:tbl>", xml, re.S):
        filas = [
            [_texto_celda(celda) for celda in re.findall(r"<w:tc>.*?</w:tc>", fila, re.S)]
            for fila in re.findall(r"<w:tr[ >].*?</w:tr>", tabla, re.S)
        ]
        tablas.append({"encabezado": filas[0], "filas": [f for f in filas[1:] if any(c.strip() for c in f)]})
    return tablas


def _texto_celda(celda):
    celda = re.sub(r"<w:br/>|</w:p>", "<w:t> </w:t>", celda)
    return html.unescape(" ".join("".join(re.findall(r"<w:t[^>]*>([^<]*)</w:t>", celda)).split()))


def importar_word(ruta):
    por_correo, por_portal, _dudosas, formularios, personas, registro = (t["filas"] for t in leer_tablas(ruta))
    registro = {f[1]: f for f in registro}
    cuenta = {"correo": 0, "portal": 0, "contactos": 0}
    for empresa, pais, _nit, dedica, correo, _fuente, estado in por_correo:
        if _crear(empresa, pais, dedica, "correo", _correos(correo), estado, registro.get(empresa)):
            cuenta["correo"] += 1
    for empresa, pais, _nit, porque, enlace in por_portal:
        if _crear(empresa, pais, porque, "portal", enlace, "", None):
            cuenta["portal"] += 1
    for empresa, enlace, nota in formularios:
        obtener_empresa(empresa, portal=enlace.strip() or None, notas=nota.strip() or None)
    for empresa, nombre, cargo, perfil in personas:
        cuenta["contactos"] += _contacto(empresa, nombre, cargo, perfil)
    Sesion.commit()
    return cuenta


def leer_lista(ruta):
    filas, encabezado = [], []
    for linea in open(ruta, encoding="utf-8"):
        celdas = [c.replace("**", "").strip() for c in linea.strip().strip("|").split("|")]
        if len(celdas) >= 5 and celdas[0] == "#":
            encabezado = celdas
        if len(celdas) < 5 or not celdas[0].isdigit():
            continue
        fila = dict(zip(encabezado, celdas, strict=False))
        como = fila.get("Cómo postular", celdas[-1])
        enlace, correo = re.search(r"https?://\S+", como), CORREO.search(como)
        canal, destino = (
            ("portal", enlace.group(0)) if enlace else ("correo", correo.group(0)) if correo else ("otro", como)
        )
        filas.append(
            {
                "nombre": re.sub(r"\s*\(.*", "", fila["Empresa"]).strip(),
                "dedica": fila.get("Qué es") or fila.get("Qué hacen"),
                "canal": canal,
                "destino": destino,
                "notas": " · ".join(v for k, v in fila.items() if k in ("Cupo", "Dónde", "Por qué sirve") and v),
            }
        )
    return filas


def importar_lista(ruta):
    nuevas = 0
    for f in leer_lista(ruta):
        if _crear(f["nombre"], None, f["dedica"], f["canal"], f["destino"], "", None, notas=f["notas"]):
            nuevas += 1
    Sesion.commit()
    return nuevas


def _crear(nombre, pais, dedica, canal, destino, estado_texto, registro, notas=None):
    empresa = obtener_empresa(nombre.strip(), pais=pais or None, dedica=dedica or None)
    Sesion.flush()
    if Sesion.scalar(select(Postulacion).where(Postulacion.empresa_id == empresa.id, Postulacion.canal == canal)):
        return False
    estado, fecha = _estado(estado_texto)
    postulacion = Postulacion(
        empresa=empresa,
        canal=canal,
        destino=destino,
        estado=estado,
        fecha_envio=fecha,
        notas=notas or _nota(estado_texto, registro),
    )
    if estado == "enviada":
        postulacion.proximo_seguimiento = fecha + timedelta(days=DIAS_SEGUIMIENTO)
        Sesion.add(
            Evento(postulacion=postulacion, tipo="correo", detalle=estado_texto, fecha=datetime.combine(fecha, time()))
        )
    Sesion.add(postulacion)
    return True


def _estado(texto):
    if texto.startswith("ENVIADO"):
        return "enviada", _fecha(texto) or date.today()
    if texto.startswith(("REBOTÓ", "NO ENVIAR")):
        return "descartada", None
    return "preparada", None


def _fecha(texto):
    m = re.search(r"(\d{1,2}) (\w{3})\w* (\d{4})", texto)
    return date(int(m.group(3)), MESES[m.group(2).lower()], int(m.group(1))) if m else None


def _nota(estado_texto, registro):
    partes = []
    if not estado_texto.startswith("ENVIADO") and estado_texto:
        partes.append(estado_texto)
    if registro and registro[4] and not registro[4].startswith(("Esperar respuesta", "Esperando respuesta")):
        partes.append(registro[4])
    return " · ".join(partes) or None


def _correos(texto):
    encontrados = CORREO.findall(texto)
    return ", ".join(encontrados) or None


def _contacto(empresa_nombre, nombre, cargo, perfil):
    empresa = obtener_empresa(empresa_nombre.strip())
    Sesion.flush()
    if not nombre.strip() or any(c.nombre == nombre.strip() for c in empresa.contactos):
        return 0
    Sesion.add(
        Contacto(empresa=empresa, nombre=nombre.strip(), cargo=cargo.strip() or None, perfil=perfil.strip() or None)
    )
    return 1
