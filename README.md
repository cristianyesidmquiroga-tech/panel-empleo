# Panel de postulaciones

<p align="center">
  <img src="docs/img/portada.svg" width="100%" alt="Una postulación avanza por los estados preparada, enviada, respuesta, entrevista y oferta">
</p>

<p align="center">
  <a href="https://github.com/cristianyesidmquiroga-tech/panel-empleo/actions/workflows/pruebas.yml"><img src="https://github.com/cristianyesidmquiroga-tech/panel-empleo/actions/workflows/pruebas.yml/badge.svg?event=pull_request" alt="Pruebas"></a>
  <a href="https://github.com/cristianyesidmquiroga-tech/panel-empleo/actions/workflows/codeql.yml"><img src="https://github.com/cristianyesidmquiroga-tech/panel-empleo/actions/workflows/codeql.yml/badge.svg?event=pull_request" alt="CodeQL"></a>
  <img src="https://img.shields.io/badge/licencia-MIT-1f5f4a" alt="Licencia MIT">
  <img src="https://img.shields.io/badge/python-3.12-1d4d8f" alt="Python 3.12">
</p>

<details>
<summary><b>Read this in English</b></summary>

A job-application tracker that runs only on your computer. Every CV you send, from a job board, LinkedIn or a direct email, goes into one list with its status, follow-up date and history. It warns you before you apply twice to the same job and tells you who to write to again today.

**Try it in one click:** open it in GitHub Codespaces with the button below. It installs itself, loads 12 made-up applications and opens the panel. You can also run the 43 tests there with `.venv/bin/pytest`.

**Works with any channel:** job boards (Computrabajo, elempleo, Magneto, Indeed, Get on Board, Torre, SENA's public employment agency), LinkedIn, direct email to HR, or anything else. The panel does not log in to those sites or apply for you: you apply wherever you want and record each application here.

**Install locally** (needs [uv](https://docs.astral.sh/uv/)):

```bash
git clone https://github.com/cristianyesidmquiroga-tech/panel-empleo.git && cd panel-empleo
scripts/instalar.sh
scripts/servidor.sh
```

Open `http://127.0.0.1:5077`. Your data lives in `datos/` and never leaves your computer. MIT license.

</details>

Cuando mandas hojas de vida a veinte, cincuenta o cien empresas, se pierde la cuenta: a quién le escribiste, quién respondió, a quién toca escribirle otra vez. Este panel lo lleva por ti. Corre en tu computador, no pide cuenta y tus datos no salen de ahí.

## Pruébalo sin instalar nada

[![Abrir en GitHub Codespaces](https://github.com/codespaces/badge.svg)](https://codespaces.new/cristianyesidmquiroga-tech/panel-empleo?quickstart=1)

El botón crea un entorno en la nube con tu cuenta de GitHub, instala el panel, carga 12 postulaciones inventadas y lo abre en el navegador. Ahí mismo puedes correr las pruebas para ver que todo pasa:

```bash
.venv/bin/pytest
```

GitHub da horas gratis de Codespaces cada mes; cuando termines, borra el entorno desde [github.com/codespaces](https://github.com/codespaces).

## Para qué sirve

**Ver todo de un vistazo.** Cuántas llevas en cada estado, filtrar por estado y buscar por empresa, correo o nota. Arriba te dice a cuántas empresas toca escribirles de nuevo hoy.

<p align="center"><img src="docs/img/resumen.gif" width="100%" alt="Lista de postulaciones filtrada por estado y búsqueda por empresa"></p>

**Llevar el hilo de cada empresa.** Cambias el estado, pones la fecha de seguimiento y anotas lo que pasó: una llamada, una respuesta, una entrevista. Cada cambio de estado queda en el historial.

<p align="center"><img src="docs/img/detalle.gif" width="100%" alt="Detalle de una postulación: cambio de estado a entrevista y nueva llamada en el historial"></p>

**No postularte dos veces a lo mismo.** Si ya tienes esa empresa con ese cargo, o el mismo enlace, el panel no la deja pasar. Si es la misma empresa con otra vacante, te avisa y decides tú.

<p align="center"><img src="docs/img/repetida.gif" width="100%" alt="Aviso de postulación repetida al crear una nueva"></p>

**Cabe en pantallas angostas:** la tabla se vuelve tarjetas.

<p align="center"><img src="docs/img/celular.png" width="300" alt="Panel en pantalla angosta, con la lista en tarjetas"></p>

## Para qué plataformas sirve

| Canal | Ejemplos |
|---|---|
| Portales de empleo | Computrabajo, elempleo, Magneto, Indeed, Get on Board, Torre, Agencia Pública de Empleo del SENA |
| LinkedIn | Postulaciones con Solicitud sencilla y mensajes a reclutadores |
| Correo directo | Hojas de vida enviadas a RR. HH. desde Gmail u otro correo |
| Otro | Ferias, referidos, WhatsApp o lo que uses |

El panel no entra a esas páginas ni se postula por ti. Tú te postulas donde quieras y aquí anotas cada envío, con su enlace.

## Cómo funciona

```mermaid
flowchart LR
    A[Te postulas en un portal,<br>LinkedIn o por correo] --> B[La anotas en el panel<br>o la importas de un JSON]
    B --> C{¿Ya existe?}
    C -- misma oferta --> D[No la deja pasar]
    C -- misma empresa, otra vacante --> E[Te avisa y decides]
    C -- nueva --> F[Queda en la lista<br>con fecha de seguimiento]
    F --> G[Cambias el estado y<br>anotas lo que pasa]
    G --> H[Preparada → Enviada → Respuesta<br>→ Entrevista → Oferta]
```

Por dentro es una app Flask con SQLite y SQLAlchemy, migraciones con Alembic y una página sin frameworks de JavaScript. Escucha solo en `127.0.0.1`: si otra página web abierta en tu navegador intenta escribir en el panel, la rechaza.

Estados: preparada, enviada, vista, respuesta, entrevista, rechazada, oferta y descartada.

## Instalar en tu computador

Necesitas [uv](https://docs.astral.sh/uv/getting-started/installation/).

```bash
git clone https://github.com/cristianyesidmquiroga-tech/panel-empleo.git && cd panel-empleo
scripts/instalar.sh
scripts/servidor.sh
```

Abre `http://127.0.0.1:5077`. Para verlo con los datos inventados:

```bash
.venv/bin/flask --app app empleo importar-correos ejemplos/postulaciones.json
```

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

Todo queda en `datos/empleo.db`, en tu computador. `datos/` y `.env` están en `.gitignore`.

## Pruebas

43 pruebas, entre ellas las de seguridad (peticiones desde otros sitios, otros dominios, cuerpos que no son JSON). Corren contra la base de `TEST_DATABASE_URL`, nunca contra la tuya, y cada prueba deshace sus cambios. En cada PR también corren CodeQL, gitleaks y Dependabot.

```bash
uv pip install -p .venv -r requisitos/dev.txt
.venv/bin/pytest
.venv/bin/ruff check .
```

## Contribuir

¿Encontraste un error o te falta algo para tu búsqueda? Abre un [issue](https://github.com/cristianyesidmquiroga-tech/panel-empleo/issues). Si el panel te sirvió, una estrella ayuda a que lo encuentre más gente.

Licencia MIT.
