import click
from flask import current_app
from flask.cli import with_appcontext
from flask_migrate import downgrade, upgrade

from kadi.cli.utils import ensure_not_prod, success, warning
from kadi.ext.db import db as database
from kadi.lib.auth.providers import auth
from kadi.modules.collections.collections import create_collection
from kadi.modules.groups.groups import create_group
from kadi.modules.permissions.cli import (
    setup_global_permissions,
    setup_system_roles,
)
from kadi.modules.records.records import create_record

def _downgrade_db():
    downgrade(directory=current_app.config['MIGRATIONS_DIR'], revision='base')

def _upgrade_db():
    upgrade(directory=current_app.config['MIGRATIONS_DIR'])

def _init_db():
    setup_global_permissions()
    setup_system_roles()

def _reset_db():
    _downgrade_db()
    _upgrade_db()
    _init_db()

@click.group()
def db():
    """Utility commands for database management."""

@db.command()
@with_appcontext
def init():
    """Initialize the database."""

    _upgrade_db()
    _init_db()

    success('Initialization complete')

@db.command()
@click.option('--i-am-sure', is_flag=True)
@click.option(
    '--init',
    type=bool,
    default=True,
    help='Initialize the database after resetting.',
)
@click.option('--force', is_flag=True)
@with_appcontext
@ensure_not_prod
def reset(i_am_sure, init, force):
    """Reset the database."""

    if not i_am_sure:
        warning("This will erase all data of database '{}'. If you are sure you"
                " want to do this, use the flag --i-am-sure."
                .format(current_app.config['SQLALCHEMY_DATABASE_URI']))
        return

    _downgrade_db()
    _upgrade_db()

    if init:
        _init_db()

    success('Reset complete')

@db.command()
@click.option('--i-am-sure', is_flag=True)
@with_appcontext
@ensure_not_prod
def test_data(i_am_sure):
    """Setup sample test data."""

    if not i_am_sure:
        warning("This will erase all data of database '{}' and replace it with"
                " sample data. If you are sure you want to do this, use the"
                " flag --i-am-sure."
                .format(current_app.config['SQLALCHEMY_DATABASE_URI']))
        return

    _reset_db()

    admin = auth.register(
        'local',
        username='admin',
        email='admin@example.com',
        password='admin123',
        system_role='admin',
    )

    member = auth.register(
        'local',
        username='member',
        email='member@example.com',
        password='member123',
        system_role='member',
    )

    guest = auth.register(
        'local',
        username='guest',
        email='guest@example.com',
        password='guest123',
        system_role='guest',
    )

    for i in range(25):
        auth.register(
            'local',
            username='user_' + str(i),
            email='user_' + str(i) + '@example.com',
            password='user1234',
        )

    for i in range(25):
        create_record(
            creator=member.user,
            identifier='sample-record-' + str(i),
            title='Sample Record ' + str(i),
            description='This is a sample Record.',
            visibility='private' if i < 10 else 'public',
        )

    for i in range(25):
        create_group(
            creator=member.user,
            identifier='sample-group-' + str(i),
            title='Sample Group ' + str(i),
            description='This is a sample Group.',
            visibility='private' if i < 10 else 'public',
        )

    for i in range(25):
        create_collection(
            creator=member.user,
            identifier='sample-collection-' + str(i),
            title='Sample Collection ' + str(i),
            description='This is a sample Collection.',
            visibility='private' if i < 10 else 'public',
        )

    database.session.commit()

    success('Setup complete')
