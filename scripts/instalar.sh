#!/bin/sh
# Instala el panel en esta carpeta: entorno de Python, .env y base de datos
set -e
cd "$(dirname "$0")/.."
command -v uv >/dev/null 2>&1 || { echo "Falta uv: https://docs.astral.sh/uv/getting-started/installation/"; exit 1; }
uv venv --python 3.12 .venv
uv pip install -p .venv -r requisitos/base.txt
[ -f .env ] || cp .env.example .env
mkdir -p datos
.venv/bin/flask --app app empleo migrar
echo "Listo. Abre el panel con: scripts/servidor.sh"
