import click
from flask.cli import FlaskGroup, routes_command, shell_command

from kadi.app import create_app


class KadiGroup(FlaskGroup):
    """Click group for use in custom commands.

    Automatically makes commands run inside an application context. Wraps
    Flask's own custom Click group.
    """

    def __init__(self, **kwargs):
        super().__init__(
            add_default_commands=False,
            add_version_option=False,
            create_app=create_app,
            **kwargs
        )

    def _load_plugin_commands(self):
        pass


@click.group(cls=KadiGroup)
def kadi():
    """The Kadi command line interface."""


kadi.add_command(routes_command)
kadi.add_command(shell_command)


from .commands.assets import assets # pylint: disable=unused-import
from .commands.celery import celery # pylint: disable=unused-import
from .commands.db import db # pylint: disable=unused-import
from .commands.files import files # pylint: disable=unused-import
from .commands.npm import npm # pylint: disable=unused-import
from .commands.search import search # pylint: disable=unused-import
from .commands.users import users # pylint: disable=unused-import
from .commands.utils import utils # pylint: disable=unused-import
