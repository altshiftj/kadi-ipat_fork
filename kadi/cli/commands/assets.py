from shutil import which
from subprocess import check_call

from flask import current_app
from flask.cli import with_appcontext
from flask_assets import assets

from kadi.cli.utils import error, success

# Add our assets commands to the Flask-Assets CLI.
assets.help = 'Utility commands for asset management.'

@assets.command()
@with_appcontext
def setup():
    """Setup frontend dependencies."""
    if not which('npm'):
        error("'npm' not found in PATH, maybe Node.js is not installed yet?")
        return

    check_call(['npm', 'install', '--prefix', current_app.static_folder])

    success('Setup complete')
