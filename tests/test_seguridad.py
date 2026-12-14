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


def test_codespace_solo_permite_su_propio_dominio(monkeypatch):
    from app import hosts_permitidos

    monkeypatch.setenv("CODESPACE_NAME", "demo-abc")
    monkeypatch.setenv("GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN", "app.github.dev")
    hosts = hosts_permitidos(5077)
    assert "demo-abc-5077.app.github.dev" in hosts
    assert "otro-5077.app.github.dev" not in hosts


def test_sin_codespace_solo_hosts_locales(monkeypatch):
    from app import hosts_permitidos

    monkeypatch.delenv("CODESPACE_NAME", raising=False)
    assert hosts_permitidos(5077) == {"127.0.0.1", "localhost"}


def test_codespace_rechaza_otro_origen(app):
    cliente = app.test_client()
    app.config["HOSTS"] = {"127.0.0.1", "localhost", "demo-abc-5077.app.github.dev"}
    try:
        ok = cliente.get("/api/postulaciones", headers={"Host": "demo-abc-5077.app.github.dev"})
        malo = cliente.post(
            "/api/postulaciones",
            json={"empresa": "X"},
            headers={"Host": "demo-abc-5077.app.github.dev", "Origin": "https://atacante.app.github.dev"},
        )
        assert ok.status_code == 200
        assert malo.status_code == 403
    finally:
        app.config["HOSTS"] = {"127.0.0.1", "localhost"}
