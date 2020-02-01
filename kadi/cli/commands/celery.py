import click
from celery.bin.celery import CeleryCommand

from flask.cli import with_appcontext

from kadi.ext.celery import celery as _celery


@click.command(context_settings={
    'ignore_unknown_options': True,
    'allow_extra_args': True,
})
@click.pass_context
@with_appcontext
def celery(ctx):
    """Manage celery."""

    cmd = CeleryCommand(_celery)
    cmd.execute_from_commandline(['kadi celery'] + ctx.args)
