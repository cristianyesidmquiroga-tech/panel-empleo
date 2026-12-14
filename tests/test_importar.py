import zipfile
from datetime import date

from sqlalchemy import select

from app.extensiones import Sesion
from app.modulos.importar import servicio
from app.modulos.postulaciones.modelos import Postulacion


def _celda(texto):
    texto = texto.replace("\n", "</w:t></w:r></w:p><w:p><w:r><w:t>").replace("|", "</w:t><w:br/><w:t>")
    return f"<w:tc><w:p><w:r><w:t>{texto}</w:t></w:r></w:p></w:tc>"


def _tabla(filas):
    return "<w:tbl>" + "".join("<w:tr>" + "".join(_celda(c) for c in f) + "</w:tr>" for f in filas) + "</w:tbl>"


def _docx(ruta):
    tablas = [
        [
            ["Empresa", "País", "NIT", "Dedica", "Correo", "Fuente", "Estado"],
            [
                "Alfa Inventada",
                "Colombia",
                "-",
                "Software",
                "rrhh@alfa.test\nempleo@alfa.test|otro@alfa.test",
                "web",
                "ENVIADO 9 dic 2026 (tanda 1)",
            ],
            ["Beta Inventada", "Colombia", "-", "Datos", "(sin correo)", "web", "REBOTÓ 9 dic 2026 – no existe"],
        ],
        [
            ["Empresa", "País", "NIT", "Por qué", "Portal"],
            ["Gama Inventada", "Chile", "-", "Crece", "https://gama.test"],
        ],
        [["Empresa", "Nota"], ["Delta Inventada", "Dudosa"]],
        [["Empresa", "Formulario", "Nota"], ["Alfa Inventada", "https://alfa.test/empleo", "CV por formulario"]],
        [
            ["Empresa", "Nombre", "Cargo", "Perfil"],
            ["Alfa Inventada", "Persona Ficticia", "Reclutadora", "https://x.test"],
        ],
        [
            ["Fecha", "Empresa", "Correo", "Estado", "Respuesta"],
            ["9 dic 2026", "Alfa Inventada", "rrhh@alfa.test", "ENVIADO", "Respondió automático"],
        ],
    ]
    xml = "<w:document><w:body>" + "".join(_tabla(t) for t in tablas) + "</w:body></w:document>"
    with zipfile.ZipFile(ruta, "w") as archivo:
        archivo.writestr("word/document.xml", xml)
    return ruta


def _por_empresa():
    return {p.empresa.nombre: p for p in Sesion.scalars(select(Postulacion))}


def test_importar_word(tmp_path):
    cuenta = servicio.importar_word(_docx(tmp_path / "seguimiento.docx"))
    assert cuenta == {"correo": 2, "portal": 1, "contactos": 1}
    datos = _por_empresa()
    alfa, beta, gama = datos["Alfa Inventada"], datos["Beta Inventada"], datos["Gama Inventada"]
    assert (alfa.estado, alfa.fecha_envio) == ("enviada", date(2026, 12, 9))
    assert alfa.proximo_seguimiento == date(2026, 12, 17)
    assert alfa.destino == "rrhh@alfa.test, empleo@alfa.test, otro@alfa.test"
    assert alfa.notas == "Respondió automático"
    assert alfa.empresa.portal == "https://alfa.test/empleo"
    assert alfa.eventos[0].fecha.date() == date(2026, 12, 9)
    assert alfa.empresa.contactos[0].nombre == "Persona Ficticia"
    assert (beta.estado, beta.destino) == ("descartada", None)
    assert (gama.canal, gama.destino, gama.estado) == ("portal", "https://gama.test", "preparada")
    assert "Delta Inventada" not in datos


def test_importar_dos_veces_no_duplica(tmp_path):
    ruta = _docx(tmp_path / "seguimiento.docx")
    servicio.importar_word(ruta)
    assert servicio.importar_word(ruta) == {"correo": 0, "portal": 0, "contactos": 0}


def test_importar_lista(tmp_path):
    ruta = tmp_path / "lista.md"
    ruta.write_text(
        "| # | Empresa | Qué es | Cupo | Cómo postular |\n|---|---|---|---|---|\n"
        "| 1 | **Épsilon Inventada** (Chile) | Datos | Aprendiz | https://epsilon.test/empleo |\n"
        "| 2 | **Zeta Inventada** | Software | Junior | rrhh@zeta.test |\n\n"
        "| # | Empresa | Dónde | Qué hacen | Por qué sirve | Cómo postular |\n|---|---|---|---|---|---|\n"
        "| 3 | **Eta Inventada** (20) | Bogotá | ERP | Toma aprendices | Por LinkedIn |\n",
        encoding="utf-8",
    )
    assert servicio.importar_lista(ruta) == 3
    datos = _por_empresa()
    assert (datos["Épsilon Inventada"].canal, datos["Épsilon Inventada"].destino) == (
        "portal",
        "https://epsilon.test/empleo",
    )
    assert (datos["Zeta Inventada"].canal, datos["Zeta Inventada"].destino) == ("correo", "rrhh@zeta.test")
    eta = datos["Eta Inventada"]
    assert (eta.canal, eta.destino, eta.empresa.dedica, eta.notas) == (
        "otro",
        "Por LinkedIn",
        "ERP",
        "Bogotá · Toma aprendices",
    )
