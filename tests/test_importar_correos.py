import json
from datetime import date

from sqlalchemy import select

from app.extensiones import Sesion
from app.modulos.importar import correos
from app.modulos.postulaciones.modelos import Postulacion


def _archivo(tmp_path, items):
    ruta = tmp_path / "correos.json"
    ruta.write_text(json.dumps(items), encoding="utf-8")
    return ruta


def _item(**datos):
    return {
        "gmail_hilo": "hilo-1",
        "empresa": "Iota Inventada",
        "cargo": "Desarrollador Junior",
        "canal": "portal",
        "destino": "Portal inventado",
        "estado": "enviada",
        "fecha_envio": "2026-12-03",
        "evento": "Postulación confirmada por el portal",
        **datos,
    }


def _postulaciones():
    Sesion.expire_all()
    return list(Sesion.scalars(select(Postulacion)))


def test_crea_postulacion_nueva_con_seguimiento(tmp_path):
    assert correos.importar(_archivo(tmp_path, [_item(canal="correo")])) == {
        "nuevas": 1,
        "actualizadas": 0,
        "ya_estaban": 0,
    }
    [p] = _postulaciones()
    assert (p.estado, p.fecha_envio, p.proximo_seguimiento) == ("enviada", date(2026, 12, 3), date(2026, 12, 11))
    assert p.eventos[0].detalle == "Postulación confirmada por el portal"
    assert all(e.fecha.date() == date(2026, 12, 3) for e in p.eventos)


def test_mismo_hilo_no_se_importa_dos_veces(tmp_path):
    ruta = _archivo(tmp_path, [_item()])
    correos.importar(ruta)
    assert correos.importar(ruta) == {"nuevas": 0, "actualizadas": 0, "ya_estaban": 1}
    assert len(_postulaciones()) == 1


def test_otro_correo_de_la_misma_oferta_actualiza(tmp_path):
    correos.importar(_archivo(tmp_path, [_item()]))
    vista = _item(
        gmail_hilo="hilo-2",
        empresa="IOTA INVENTADA S.A.S.",
        estado="vista",
        fecha_evento="2026-12-13",
        evento="La empresa vio la hoja de vida",
    )
    assert correos.importar(_archivo(tmp_path, [vista]))["actualizadas"] == 1
    [p] = _postulaciones()
    assert p.estado == "vista"
    assert [e.detalle for e in p.eventos][:2] == ["La empresa vio la hoja de vida", "enviada → vista"]


def test_no_baja_de_estado(tmp_path):
    correos.importar(_archivo(tmp_path, [_item(estado="respuesta")]))
    correos.importar(_archivo(tmp_path, [_item(gmail_hilo="hilo-3", estado="enviada")]))
    assert _postulaciones()[0].estado == "respuesta"


def test_empresa_preparada_sin_cargo_pasa_a_enviada(cliente, tmp_path):
    cliente.post(
        "/api/postulaciones",
        json={"empresa": "Kappa Inventada Colombia", "canal": "portal", "destino": "kappa.test/empleo"},
    )
    correos.importar(_archivo(tmp_path, [_item(empresa="Kappa Inventada", destino="LinkedIn", canal="linkedin")]))
    [p] = _postulaciones()
    assert (p.estado, p.canal, p.destino, p.cargo) == ("enviada", "linkedin", "LinkedIn", "Desarrollador Junior")
    assert p.fecha_envio == date(2026, 12, 3)


def test_portal_no_lleva_seguimiento_y_rechazada_lo_quita(tmp_path):
    correos.importar(_archivo(tmp_path, [_item(proximo_seguimiento="2026-12-20")]))
    assert _postulaciones()[0].proximo_seguimiento == date(2026, 12, 20)
    correos.importar(_archivo(tmp_path, [_item(gmail_hilo="hilo-4", estado="rechazada")]))
    assert (_postulaciones()[0].estado, _postulaciones()[0].proximo_seguimiento) == ("rechazada", None)
    correos.importar(_archivo(tmp_path, [_item(gmail_hilo="hilo-5", empresa="Lambda Inventada")]))
    assert (
        Sesion.scalar(
            select(Postulacion).where(Postulacion.cargo.is_not(None), Postulacion.estado == "enviada")
        ).proximo_seguimiento
        is None
    )
