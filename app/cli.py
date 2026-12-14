import click
from alembic import command
from alembic.config import Config

from app import config
from app.modulos.importar import correos
from app.modulos.importar import servicio as importar
from app.modulos.postulaciones import servicio as postulaciones


@click.group("empleo")
def grupo():
    pass


@grupo.command("migrar")
def migrar():
    ajustes = Config(str(config.RAIZ / "migrations" / "alembic.ini"))
    command.upgrade(ajustes, "head")
    click.echo("Base al día")


@grupo.command("importar-word")
@click.argument("ruta", type=click.Path(exists=True, dir_okay=False))
def importar_word(ruta):
    click.echo(f"Importado: {importar.importar_word(ruta)}")


@grupo.command("importar-lista")
@click.argument("ruta", type=click.Path(exists=True, dir_okay=False))
def importar_lista(ruta):
    click.echo(f"Empresas nuevas: {importar.importar_lista(ruta)}")


@grupo.command("importar-correos")
@click.argument("ruta", type=click.Path(exists=True, dir_okay=False))
def importar_correos(ruta):
    click.echo(f"Correos: {correos.importar(ruta)}")


@grupo.command("repetidas")
@click.argument("empresa")
@click.option("--cargo")
@click.option("--enlace", "enlace_oferta")
@click.option("--correo", "destino")
def repetidas(empresa, cargo, enlace_oferta, destino):
    datos = {"empresa": empresa, "cargo": cargo, "enlace_oferta": enlace_oferta, "destino": destino}
    coincidencias = postulaciones.repetidas(datos)
    if not coincidencias:
        click.echo("Sin postulaciones parecidas: se puede postular")
    for c in coincidencias:
        click.echo(f"{c['motivo']}: #{c['id']} {c['empresa']} · {c['cargo'] or 'sin cargo'} · {c['estado']}")
