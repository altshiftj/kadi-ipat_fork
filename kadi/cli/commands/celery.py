import click
from celery.bin.celery import CeleryCommand

from kadi.cli.main import kadi
from kadi.ext.celery import celery as _celery


@kadi.command(context_settings={
    'ignore_unknown_options': True,
    'allow_extra_args': True,
})
@click.pass_context
def celery(ctx):
    """Celery wrapper command."""

    cmd = CeleryCommand(_celery)
    cmd.execute_from_commandline(['kadi celery'] + ctx.args)
