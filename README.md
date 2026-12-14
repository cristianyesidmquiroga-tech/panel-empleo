# Panel de postulaciones

<details><summary><b>Read this in English</b></summary>

Local job-application tracker. Flask + SQLAlchemy + Alembic on SQLite, served only on `127.0.0.1`. It tracks each company, its contacts, the application status (prepared, sent, seen, reply, interview, rejected, offer, discarded), follow-up dates and a history of events. It can import the Word tracker and a Markdown list of companies.

</details>

Panel para llevar las postulaciones de empleo en este Mac. Flask, SQLAlchemy y Alembic sobre SQLite; solo escucha en `127.0.0.1`.

Cada postulación tiene empresa, canal (correo, portal, LinkedIn u otro), estado, fecha de envío, próximo seguimiento, notas e historial.

## Uso

```bash
uv venv --python 3.12 .venv && uv pip install -p .venv -r requisitos/dev.txt
cp .env.example .env
.venv/bin/flask --app app empleo migrar
scripts/servidor.sh
```

Importar el seguimiento en Word o una lista de empresas en Markdown:

```bash
.venv/bin/flask --app app empleo importar-word ruta/al/archivo.docx
.venv/bin/flask --app app empleo importar-lista ruta/a/lista.md
```

Antes de postularse, revisar si ya hay una postulación parecida (misma oferta, mismo correo o misma empresa):

```bash
.venv/bin/flask --app app empleo repetidas "Empresa" --cargo "Desarrollador Junior"
```

Registrar postulaciones encontradas en Gmail (un JSON con `gmail_hilo`; el mismo hilo no se registra dos veces):

```bash
.venv/bin/flask --app app empleo importar-correos datos/importaciones/archivo.json
```

## Pruebas

Corren contra la base de `TEST_DATABASE_URL`, nunca contra la real; cada prueba deshace sus cambios.

```bash
.venv/bin/pytest
.venv/bin/ruff check .
```
