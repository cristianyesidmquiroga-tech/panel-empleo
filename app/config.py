import os
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent


def _leer_env():
    archivo = RAIZ / ".env"
    if not archivo.exists():
        return
    for linea in archivo.read_text(encoding="utf-8").splitlines():
        clave, igual, valor = linea.partition("=")
        if igual and clave.strip() and not linea.lstrip().startswith("#"):
            os.environ.setdefault(clave.strip(), valor.strip())


def _url_absoluta(url):
    prefijo = "sqlite:///"
    if url.startswith(prefijo) and not url[len(prefijo) :].startswith("/"):
        return prefijo + str(RAIZ / url[len(prefijo) :])
    return url


def cargar():
    _leer_env()
    url = os.environ.get("DATABASE_URL")
    if not url:
        raise RuntimeError("Falta DATABASE_URL en .env (ver .env.example)")
    return {
        "DATABASE_URL": _url_absoluta(url),
        "PUERTO": int(os.environ.get("PUERTO", "5077")),
    }


def url_pruebas():
    _leer_env()
    url = os.environ.get("TEST_DATABASE_URL")
    if not url:
        raise RuntimeError("Falta TEST_DATABASE_URL: las pruebas nunca usan la base real")
    real = os.environ.get("DATABASE_URL")
    if real and _url_absoluta(real) == _url_absoluta(url):
        raise RuntimeError("TEST_DATABASE_URL no puede ser la misma base que DATABASE_URL")
    return _url_absoluta(url)
