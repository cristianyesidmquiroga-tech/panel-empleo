import pytest

from app import config


def test_host_externo_es_403(cliente):
    assert cliente.get("/api/postulaciones", headers={"Host": "atacante.test"}).status_code == 403


def test_origen_externo_no_puede_escribir(cliente):
    respuesta = cliente.post("/api/postulaciones", json={"empresa": "X"}, headers={"Origin": "https://atacante.test"})
    assert respuesta.status_code == 403


def test_formulario_sin_json_es_415(cliente):
    assert cliente.post("/api/postulaciones", data={"empresa": "X"}).status_code == 415


def test_cuerpo_json_que_no_es_objeto_es_422(cliente):
    assert cliente.post("/api/postulaciones", json=["X"]).status_code == 422


def test_cabeceras_de_seguridad(cliente):
    cabeceras = cliente.get("/").headers
    assert "default-src 'self'" in cabeceras["Content-Security-Policy"]
    assert cabeceras["X-Content-Type-Options"] == "nosniff"


def test_pruebas_no_usan_la_base_real(monkeypatch):
    monkeypatch.setenv("DATABASE_URL", "sqlite:///datos/empleo.db")
    monkeypatch.setenv("TEST_DATABASE_URL", "sqlite:///datos/empleo.db")
    with pytest.raises(RuntimeError):
        config.url_pruebas()


def test_pruebas_fallan_sin_base_propia(monkeypatch):
    monkeypatch.setattr(config, "_leer_env", lambda: None)
    monkeypatch.delenv("TEST_DATABASE_URL", raising=False)
    with pytest.raises(RuntimeError):
        config.url_pruebas()
