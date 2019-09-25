from shutil import which
from subprocess import check_call

from flask import current_app
from flask.cli import with_appcontext
from flask_assets import assets, _webassets_cmd

from kadi.cli.utils import danger, success


# Add our asset commands to the Flask-Assets CLI.
assets.help = 'Utility commands for asset management.'


@assets.command()
@with_appcontext
def setup():
    """Setup frontend dependencies."""
    if not which('npm'):
        danger("'npm' not found in PATH, maybe Node.js is not installed yet?")
        return

    check_call(['npm', 'install', '--prefix', current_app.static_folder])

    # Prebuild the registered bundles as well.
    _webassets_cmd('build')

    success('Setup complete')
