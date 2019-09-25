import os
import sys

import click
from flask import current_app
from flask.cli import with_appcontext
from jinja2 import Template

from kadi.cli.utils import echo, danger, success


def _generate_config(template_name, _outfile=None, **kwargs):
    template_path = os.path.join(
        current_app.root_path,
        'cli',
        'templates',
        template_name,
    )


    with open(template_path) as file:
        template = Template(file.read())

    rendered_template = template.render(**kwargs)

    if _outfile is not None:
        if os.path.exists(_outfile.name):
            danger("'{}' already exists.".format(_outfile.name))
            return

        _outfile.write(rendered_template)
        success("Generated '{}' successfully.".format(_outfile.name))
    else:
        echo('\n' + rendered_template, bold=True)


@click.group()
def utils():
    """Miscellaneous utility commands."""


@utils.command()
def secret_key():
    """Generate a random secret key."""
    echo(os.urandom(24).hex())


@utils.command()
@with_appcontext
def config():
    """Print the current app configuration."""
    config = ['{}: {}'.format(k, v) for k, v in current_app.config.items()]
    for item in sorted(config):
        echo(item)


@utils.command()
@click.option(
    '--out',
    type=click.File(mode='w'),
    help='Output file (e.g. kadi.conf).',
)
@with_appcontext
def apache(out):
    """Generate a basic Apache web server configuration."""
    kadi_root = current_app.root_path
    storage_path = current_app.config['STORAGE_PATH']
    uploads_path = current_app.config['UPLOADS_PATH']

    server_name = click.prompt('Server name (e.g. kadi4mat.edu)')
    cert_file = click.prompt(
        'Certificate file',
        default='/etc/ssl/certs/kadi.crt',
    )
    key_file = click.prompt(
        'Key file',
        default='/etc/ssl/private/kadi.key',
    )

    _generate_config(
        'kadi.conf',
        _outfile=out,
        kadi_root=kadi_root,
        storage_path=storage_path,
        uploads_path=uploads_path,
        server_name=server_name,
        cert_file=cert_file,
        key_file=key_file,
    )


@utils.command()
@click.option(
    '--out',
    type=click.File(mode='w'),
    help='Output file (e.g. kadi.ini).',
)
@with_appcontext
def uwsgi(out):
    """Generate a basic uWSGI application server configuration."""
    kadi_root = current_app.root_path
    venv_path = sys.base_prefix

    uid = click.prompt('User the server will run under', default='kadi')
    gid = click.prompt('Group the server will run under', default='www-data')
    kadi_config = click.prompt(
        'Kadi config file',
        default='/opt/kadi/config/kadi.py',
    )

    _generate_config(
        'kadi.ini',
        _outfile=out,
        kadi_root=kadi_root,
        venv_path=venv_path,
        uid=uid,
        gid=gid,
        kadi_config=kadi_config,
    )


@utils.command()
@click.option(
    '--out',
    type=click.File(mode='w'),
    help='Output file (e.g. kadi-celery.service).',
)
@with_appcontext
def celery(out):
    """Generate a basic systemd unit file for Celery."""
    kadi_bin = os.path.join(sys.base_prefix, 'bin', 'kadi')

    uid = click.prompt('User the service will run under', default='kadi')
    gid = click.prompt('Group the service will run under', default='www-data')
    kadi_config = click.prompt(
        'Kadi config file',
        default='/opt/kadi/config/kadi.py',
    )

    _generate_config(
        'kadi-celery.service',
        _outfile=out,
        kadi_bin=kadi_bin,
        uid=uid,
        gid=gid,
        kadi_config=kadi_config,
    )


@utils.command()
@click.option(
    '--out',
    type=click.File(mode='w'),
    help='Output file (e.g. kadi-celerybeat.service).',
)
@with_appcontext
def celerybeat(out):
    """Generate a basic systemd unit file for Celery beat."""
    kadi_bin = os.path.join(sys.base_prefix, 'bin', 'kadi')

    uid = click.prompt('User the service will run under', default='kadi')
    gid = click.prompt('Group the service will run under', default='www-data')
    kadi_config = click.prompt(
        'Kadi config file',
        default='/opt/kadi/config/kadi.py',
    )

    _generate_config(
        'kadi-celerybeat.service',
        _outfile=out,
        kadi_bin=kadi_bin,
        uid=uid,
        gid=gid,
        kadi_config=kadi_config,
    )
