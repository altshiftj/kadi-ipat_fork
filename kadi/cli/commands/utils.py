from os import urandom

import click
from flask import current_app
from flask.cli import with_appcontext

from kadi.cli.utils import echo

@click.group()
def utils():
    """Miscellaneous utility commands."""

@utils.command()
def secret_key():
    """Generate a random Secret Key."""
    echo(urandom(24).hex())

@utils.command()
@with_appcontext
def config():
    """Print the current app configuration."""
    config = ['{}: {}'.format(k, v) for k, v in current_app.config.items()]
    for entry in sorted(config):
        echo(entry)
