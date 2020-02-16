import string
import sys
from random import SystemRandom

import click
from flask import current_app

from kadi.cli.main import kadi
from kadi.cli.utils import echo, danger, success
from kadi.ext.db import db
from kadi.modules.accounts.forms import RegistrationForm
from kadi.modules.accounts.providers import LocalProvider


@kadi.group()
def users():
    """Utility commands for local user management."""


@users.command()
def create():
    """Create a new local user."""
    if not LocalProvider.is_registered():
        danger('Local provider not registered in the application.')
        sys.exit(1)

    username = click.prompt('Username')
    email = click.prompt('Email')
    displayname = click.prompt('Display name', default=username)

    system_roles = sorted(list(current_app.config['SYSTEM_ROLES'].keys()))
    system_role = click.prompt(
        'System role',
        type=click.Choice(system_roles, case_sensitive=False),
        default=LocalProvider.Meta.defaults['default_system_role'],
    )

    form = RegistrationForm(
        meta={'csrf': False},
        data={
            'username': username,
            'email': email,
            'displayname': displayname,
        },
    )

    del form.password
    del form.password2

    if not form.validate():
        for error in form.errors.get('username', []):
            danger('[Username] ' + error)

        for error in form.errors.get('email', []):
            danger('[Email] ' + error)

        sys.exit(1)

    alphanum = string.ascii_letters + string.digits
    password = ''.join(SystemRandom().choice(alphanum) for _ in range(16))

    identity = LocalProvider.register(
        username=form.username.data,
        email=form.email.data,
        displayname=form.displayname.data,
        password=password,
        system_role=system_role,
    )

    if identity:
        echo('\n{:12s}{}'.format('Displayname', displayname))
        echo('{:12s}{}'.format('Username', username))
        echo('{:12s}{}'.format('Email', email))
        echo('{:12s}{}'.format('System role', system_role))

        if click.confirm('Do you want to create this user?'):
            db.session.commit()

            success('User created successfully\n')
            echo('Generated password: ' + password)
    else:
        danger('Error creating user')
