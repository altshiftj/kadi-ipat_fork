import os
from shutil import which
from subprocess import check_call

import click
from flask import current_app
from flask.cli import FlaskGroup, with_appcontext
from flask_assets import assets

from .commands.db import db
from .commands.files import files
from .commands.search import search
from .commands.utils import utils
from .utils import error, success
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

# Reuse and customize the Flask-Assets CLI.
@assets.command()
@with_appcontext
def setup():
    """Setup frontend dependencies."""
    if not which('npm'):
        error("'npm' not found in PATH, maybe Node.js is not installed yet?")
        return

    check_call('npm install --prefix {}'
               .format(current_app.static_folder).split())

    success('Setup complete')

assets.help = 'Utility commands for asset management.'

kadi.add_command(assets)
kadi.add_command(db)
kadi.add_command(files)
kadi.add_command(search)
kadi.add_command(utils)
