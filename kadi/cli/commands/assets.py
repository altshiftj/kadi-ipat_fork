import contextlib
import os
import sys
import shutil
import subprocess

import click
from flask import current_app
from flask_static_digest.digester import clean as _clean, compile as _compile
from flask.cli import with_appcontext

from kadi.cli.utils import danger, success


@click.group()
def assets():
    """Utility commands for asset management."""


def _npm(cmd):
    if not shutil.which('npm'):
        danger("'npm' not found in PATH, maybe Node.js is not installed?")
        sys.exit()

    npm_prefix = ['--prefix', current_app.config['ASSETS_PATH']]
    subprocess.check_call(['npm'] + cmd.split() + npm_prefix)


def _compile_assets():
    with open(os.devnull, 'w') as f:
        with contextlib.redirect_stdout(f):
            _compile(
                current_app.static_folder,
                current_app.static_folder,
                current_app.config.get('FLASK_STATIC_DIGEST_BLACKLIST_FILTER'),
                current_app.config.get('FLASK_STATIC_DIGEST_GZIP_FILES'),
            )


def _clean_assets():
    with open(os.devnull, 'w') as f:
        with contextlib.redirect_stdout(f):
            _clean(
                current_app.static_folder,
                current_app.config.get('FLASK_STATIC_DIGEST_BLACKLIST_FILTER'),
                current_app.config.get('FLASK_STATIC_DIGEST_GZIP_FILES'),
            )

    shutil.rmtree(
        os.path.join(current_app.static_folder, 'dist'),
        ignore_errors=True,
    )


@assets.command()
@with_appcontext
def build():
    """Install frontend dependencies and build assets for production."""

    _clean_assets()
    _npm('install')
    _npm('run build')
    _compile_assets()

    success('Assets built successfully')


@assets.command()
@with_appcontext
def dev():
    """Install frontend dependencies and build assets for development."""

    _clean_assets()
    _npm('install')
    _npm('run dev')

    success('Assets built successfully')


@assets.command()
@with_appcontext
def clean():
    """Clean built assets."""

    _clean_assets()
    success('Assets cleaned successfully')


@assets.command()
@with_appcontext
def watch():
    """Build assets for development and watch them for changes."""

    _npm('run watch')
