import click
from flask import current_app
from flask.cli import with_appcontext
from flask_migrate import downgrade, upgrade

from kadi.ext.db import db as database
from kadi.modules.collections.collections import create_collection
from kadi.modules.groups.groups import create_group
from kadi.modules.permissions.cli import setup_permissions, setup_system_roles
from kadi.modules.records.records import create_record
from kadi.modules.users.users import register_user

def _init_db():
    upgrade(directory=current_app.config['MIGRATIONS_DIR'])
    setup_permissions()
    setup_system_roles()

def _reset_db():
    downgrade(directory=current_app.config['MIGRATIONS_DIR'], revision='base')
    upgrade(directory=current_app.config['MIGRATIONS_DIR'])

@click.group()
def db():
    """Utility commands for managing the database."""

@db.command()
@with_appcontext
def init():
    """Initialize the database."""

    _init_db()
    print('Initialization complete')

@db.command()
@click.option('--i-am-sure', is_flag=True)
@with_appcontext
def reset(i_am_sure):
    """Reset the database."""

    if not i_am_sure:
        print('Warning: This will erase all data. If you are sure you want'
              ' to do this, use the flag --i-am-sure.')
        return

    _reset_db()
    print('Reset complete')

@db.command()
@click.option('--i-am-sure', is_flag=True)
@with_appcontext
def test_data(i_am_sure):
    """Setup sample test data."""

    if not i_am_sure:
        print('Warning: This will erase all data and replace it with sample'
              ' data. If you are sure you want to do this, use the flag'
              ' --i-am-sure.')
        return

    _reset_db()
    _init_db()

    admin = register_user(
        username='admin',
        email='admin@example.com',
        password='admin123',
        system_role='admin',
        send_mail=False,
    )

    member = register_user(
        username='member',
        email='member@example.com',
        password='member123',
        system_role='member',
        send_mail=False,
    )

    guest = register_user(
        username='guest',
        email='guest@example.com',
        password='guest123',
        system_role='guest',
        send_mail=False,
    )

    for i in range(25):
        register_user(
            username='user_' + str(i),
            email='user_' + str(i) + '@example.com',
            password='user1234',
            system_role='member',
            send_mail=False,
        )

    for i in range(25):
        create_record(
            creator=member,
            identifier='sample-record-' + str(i),
            title='Sample Record ' + str(i),
            description='This is a sample Record.',
            visibility='private' if i < 10 else 'public',
        )

    for i in range(25):
        create_group(
            creator=member,
            identifier='sample-group-' + str(i),
            title='Sample Group ' + str(i),
            description='This is a sample Group.',
            visibility='private' if i < 10 else 'public',
        )

    for i in range(25):
        create_collection(
            creator=member,
            identifier='sample-collection-' + str(i),
            title='Sample Collection ' + str(i),
            description='This is a sample Collection.',
            visibility='private' if i < 10 else 'public',
        )

    database.session.commit()
    print('Setup complete')
