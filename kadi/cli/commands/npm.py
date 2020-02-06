import click

from kadi.cli.main import kadi
from kadi.cli.utils import run_npm


@kadi.command(context_settings={
    'ignore_unknown_options': True,
    'allow_extra_args': True,
})
@click.pass_context
def npm(ctx):
    """npm wrapper command."""
    run_npm(ctx.args)

