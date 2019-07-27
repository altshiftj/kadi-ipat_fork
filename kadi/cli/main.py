import click
from flask.cli import FlaskGroup
from flask_assets import assets
from flask_migrate.cli import db as migrate

from .db import db
from .files import files
from .search import search
from .utils import utils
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

# Add Flask-Migrate's CLI to our own db command.
db.add_command(migrate, name='migrate')

kadi.add_command(assets)
kadi.add_command(db)
kadi.add_command(files)
kadi.add_command(search)
kadi.add_command(utils)
