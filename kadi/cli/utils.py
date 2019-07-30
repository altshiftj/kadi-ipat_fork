from functools import wraps

import click
from flask import current_app

def echo(msg, fg=None, bold=False):
    click.secho(msg, fg=fg, bold=bold)

def warning(msg, bold=False):
    echo(msg, fg='yellow', bold=bold)

def error(msg, bold=False):
    echo(msg, fg='red', bold=bold)

def success(msg, bold=False):
    echo(msg, fg='green', bold=bold)

def ensure_not_prod(func):
    @wraps(func)
    def decorated_command(*args, **kwargs):
        if current_app.env == 'production':
            force = kwargs.get('force')
            if force is not None:
                if not force:
                    warning('You are working inside a production environment'
                            ' and running this command could be dangerous. If'
                            ' you know what you are doing, use the flag'
                            ' --force.', bold=True)
                else:
                    return func(*args, **kwargs)
            else:
                error('This command cannot be used when working inside a'
                      ' production environment.')
        else:
            return func(*args, **kwargs)
    return decorated_command
