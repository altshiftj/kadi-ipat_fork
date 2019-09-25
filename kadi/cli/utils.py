from functools import wraps

import click
from flask import current_app


def echo(msg, fg=None, bold=False):
    click.secho(msg, fg=fg, bold=bold)


def warning(msg, bold=False):
    echo(msg, fg='yellow', bold=bold)


def danger(msg, bold=False):
    echo(msg, fg='red', bold=bold)


def success(msg, bold=False):
    echo(msg, fg='green', bold=bold)


def ensure_not_prod(allow_force=False):
    def decorator(func):
        if allow_force:
            func = click.option(
                '--force',
                is_flag=True,
                help='Run this command in a production environment.',
            )(func)

        @wraps(func)
        def decorated_command(*args, **kwargs):
            force = kwargs.pop('force', False)
            if current_app.env == 'production':
                if allow_force:
                    if force:
                        return func(*args, **kwargs)
                    else:
                        warning(
                            'You are working inside a production environment'
                            ' and running this command could be dangerous. If'
                            ' you want to run it regardless, use the flag'
                            ' --force.',
                            bold=True,
                        )
                else:
                    danger('This command cannot be used when working inside a'
                           ' production environment.')
            else:
                return func(*args, **kwargs)

        return decorated_command
    return decorator
