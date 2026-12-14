#!/bin/sh
# Abre el panel solo en este Mac (127.0.0.1); se apaga con Ctrl+C
cd "$(dirname "$0")/.." || exit 1
PUERTO=${PUERTO:-$(grep -E '^PUERTO=' .env | cut -d= -f2)}
exec .venv/bin/flask --app app run --host 127.0.0.1 --port "${PUERTO:-5077}"
