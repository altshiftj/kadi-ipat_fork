from functools import wraps

import click
from flask import current_app


def echo(msg, **kwargs):
    click.secho(msg, **kwargs)


def warning(msg, **kwargs):
    echo(msg, fg='yellow', **kwargs)


def danger(msg, **kwargs):
    echo(msg, fg='red', **kwargs)


def success(msg, **kwargs):
    echo(msg, fg='green', **kwargs)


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
