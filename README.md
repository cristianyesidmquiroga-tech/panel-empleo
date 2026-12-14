# Panel de postulaciones

<details><summary><b>Read this in English</b></summary>

A local job-application tracker that runs only on your computer (`127.0.0.1`). It keeps each application with its company, role, channel (email, job board, LinkedIn), status, follow-up date and history, and it warns you before you apply twice to the same job.

**Works with any channel:** job boards (Computrabajo, elempleo, Magneto, Indeed, Get on Board, Torre, SENA's public employment agency), LinkedIn, direct email to HR, or anything else. The panel does not log in to those sites or apply for you: you apply wherever you want and record each application here, with its link, to follow up and avoid applying twice.

**Install** (needs [uv](https://docs.astral.sh/uv/)):

```bash
git clone <repo-url> panel-empleo && cd panel-empleo
scripts/instalar.sh
scripts/servidor.sh
```

Open `http://127.0.0.1:5077`. To try it with made-up data: `.venv/bin/flask --app app empleo importar-correos ejemplos/postulaciones.json`.

**Commands**

- `empleo repetidas "Company" --cargo "Role" --correo "hr@company.com"`: lists applications that look like this one (same job, same email or same company).
- `empleo importar-correos file.json`: adds applications from a JSON list (see `ejemplos/postulaciones.json`). The same `gmail_hilo` is never added twice.
- `empleo importar-lista file.md`: adds companies from a Markdown table with the columns `#`, `Empresa`, `Cómo postular`.

Your data lives in `datos/` and never leaves your computer. MIT license.

</details>

Panel para llevar tus postulaciones de empleo. Corre solo en tu computador (`127.0.0.1`). Cada postulación guarda la empresa, el cargo, el canal (correo, portal o LinkedIn), el estado, la fecha de seguimiento y su historial. Si intentas postularte dos veces a la misma oferta, te avisa.

Estados: preparada, enviada, vista, respuesta, entrevista, rechazada, oferta y descartada.

## Para qué plataformas sirve

Llevas en un solo lugar todo lo que envías, venga de donde venga:

| Canal | Ejemplos |
|---|---|
| Portales de empleo | Computrabajo, elempleo, Magneto, Indeed, Get on Board, Torre, Agencia Pública de Empleo del SENA |
| LinkedIn | Postulaciones con Solicitud sencilla y mensajes a reclutadores |
| Correo directo | Hojas de vida enviadas a RR. HH. desde Gmail u otro correo |
| Otro | Ferias, referidos, WhatsApp o lo que uses |

El panel no entra a esas páginas ni se postula por ti: tú te postulas donde quieras y aquí anotas cada envío, con su enlace, para hacerle seguimiento y no repetirte.

## Instalar

Necesitas [uv](https://docs.astral.sh/uv/getting-started/installation/).

```bash
git clone <url-del-repo> panel-empleo && cd panel-empleo
scripts/instalar.sh
scripts/servidor.sh
```

Abre `http://127.0.0.1:5077`. Para verlo con datos inventados:

```bash
.venv/bin/flask --app app empleo importar-correos ejemplos/postulaciones.json
```

## Cómo se usa

- Toca una empresa para cambiar el estado, la fecha de seguimiento, el cargo o las notas, y para anotar lo que pase (una llamada, una respuesta, una entrevista).
- Arriba ves cuántas empresas tienes para escribir de nuevo hoy.
- Si creas una postulación igual a otra (misma empresa y cargo, o mismo enlace), el panel no la deja pasar. Si es la misma empresa o el mismo correo con otra vacante, te avisa y puedes crearla igual.

## Comandos

```bash
# ¿Ya me postulé a algo parecido?
.venv/bin/flask --app app empleo repetidas "Empresa" --cargo "Desarrollador Junior" --correo "rrhh@empresa.com"

# Agregar postulaciones desde un JSON (formato en ejemplos/postulaciones.json)
.venv/bin/flask --app app empleo importar-correos archivo.json

# Agregar empresas desde una tabla Markdown con columnas #, Empresa y Cómo postular
.venv/bin/flask --app app empleo importar-lista lista.md
```

Cada elemento del JSON lleva `gmail_hilo` (cualquier identificador único, por ejemplo el id del hilo de Gmail), así que correr el mismo archivo dos veces no repite nada.

## Tus datos

Todo queda en `datos/empleo.db`, en tu computador. `datos/` y `.env` están en `.gitignore`. El panel rechaza peticiones que no vengan de `127.0.0.1` o `localhost`.

## Pruebas

Corren contra la base de `TEST_DATABASE_URL`, nunca contra la tuya, y cada prueba deshace sus cambios.

```bash
uv pip install -p .venv -r requisitos/dev.txt
.venv/bin/pytest
.venv/bin/ruff check .
```

Licencia MIT.
