import click
from flask.cli import FlaskGroup, shell_command

from .commands.assets import assets
from .commands.celery import celery
from .commands.db import db
from .commands.files import files
from .commands.search import search
from .commands.users import users
from .commands.utils import utils
from kadi.app import create_app


# Stop Flask from adding extension commands automatically.
FlaskGroup._load_plugin_commands = lambda _: None


@click.group(
    cls=FlaskGroup,
    create_app=create_app,
    add_default_commands=False,
    add_version_option=False,
)
def kadi():
    """The Kadi command line interface."""


kadi.add_command(shell_command)
kadi.add_command(assets)
kadi.add_command(celery)
kadi.add_command(db)
kadi.add_command(files)
kadi.add_command(search)
kadi.add_command(users)
kadi.add_command(utils)

