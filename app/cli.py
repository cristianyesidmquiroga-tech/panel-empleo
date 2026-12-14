import click
from alembic import command
from alembic.config import Config

import config
from app.modulos.importar import servicio as importar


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
