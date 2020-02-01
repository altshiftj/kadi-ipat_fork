import click
from flask import current_app
from flask.cli import with_appcontext
from flask_migrate import downgrade as _downgrade, upgrade as _upgrade

from kadi.cli.utils import echo, ensure_not_prod, success, warning
from kadi.ext.db import db as _db
from kadi.modules.accounts.providers import LocalProvider
from kadi.lib.db import get_class_by_tablename
from kadi.lib.revisions.utils import revision_context
from kadi.lib.utils import rgetattr
from kadi.modules.collections.core import create_collection
from kadi.modules.groups.core import create_group
from kadi.modules.permissions.models import Permission, Role
from kadi.modules.records.core import create_record


@click.group()
def db():
    """Utility commands for database management."""


def _setup_global_permissions():
    for tablename in _db.metadata.tables.keys():
        model = get_class_by_tablename(tablename)

        actions = rgetattr(model, 'Meta.permissions', {}) \
            .get('global_actions', {})
        for action, _ in actions:
            permission = Permission.query \
                .filter_by(action=action, object=tablename, object_id=None) \
                .first()

            if not permission:
                permission = Permission.create(action=action, object=tablename)
                echo('Global permission ({}, {}) added.'
                     .format(action, tablename))

    _db.session.commit()


def _setup_system_roles():
    for name, objects in current_app.config['SYSTEM_ROLES'].items():
        role = Role.query \
            .filter_by(name=name, object=None, object_id=None) \
            .first()

        if not role:
            role = Role.create(name=name)
            echo('System role ({}) added.'.format(name))

        for object_name, actions in objects.items():
            for action in actions:
                permission = Permission.query.filter_by(
                    action=action,
                    object=object_name,
                    object_id=None,
                ).first()

                if permission not in role.permissions:
                    role.permissions.append(permission)
                    echo('Global permission ({}, {}) added to system role'
                         ' ({}).'
                         .format(action, object_name, name))

    _db.session.commit()


def _upgrade_db():
    _upgrade(directory=current_app.config['MIGRATIONS_PATH'])


def _downgrade_db():
    _downgrade(
        directory=current_app.config['MIGRATIONS_PATH'],
        revision='base',
    )


def _init_db():
    _upgrade_db()
    _setup_global_permissions()
    _setup_system_roles()


def _reset_db():
    _downgrade_db()
    _init_db()


@db.command()
@with_appcontext
def upgrade():
    """Upgrade the database schema."""

    _upgrade_db()
    success('Upgrade complete')


@db.command()
@with_appcontext
def init():
    """Initialize the database."""

    _init_db()
    success('Initialization complete')


@db.command()
@click.option('--i-am-sure', is_flag=True)
@with_appcontext
@ensure_not_prod()
def reset(i_am_sure):
    """Reset and reinitialize the database."""

    if not i_am_sure:
        warning("This will erase all data of database '{}'. If you are sure"
                " you want to do this, use the flag --i-am-sure."
                .format(current_app.config['SQLALCHEMY_DATABASE_URI']))
        return

    _reset_db()
    success('Reset complete')


@db.command()
@click.option('--i-am-sure', is_flag=True)
@with_appcontext
@ensure_not_prod()
def test_data(i_am_sure):
    """Reset the database and setup sample test data."""

    if not i_am_sure:
        warning("This will erase all data of database '{}' and replace it with"
                " sample data. If you are sure you want to do this, use the"
                " flag --i-am-sure."
                .format(current_app.config['SQLALCHEMY_DATABASE_URI']))
        return

    _reset_db()

    echo('Setting up sample data...')

    # Admin (can do anything)
    admin = LocalProvider.register(
        username='admin',
        email='admin@example.com',
        displayname='Admin',
        password='admin123',
        system_role='admin',
    )

    # Normal member (can create new resources)
    member = LocalProvider.register(
        username='member',
        email='member@example.com',
        displayname='Member',
        password='member123',
        system_role='member',
    )

    # Guest (read only access)
    guest = LocalProvider.register(
        username='guest',
        email='guest@example.com',
        displayname='Guest',
        password='guest123',
        system_role='guest',
    )

    # Local sample users
    for i in range(1, 31):
        LocalProvider.register(
            username='user_' + str(i),
            email='user_' + str(i) + '@example.com',
            displayname='User ' + str(i),
            password='user1234',
        )

    # Sample resources
    with revision_context(member.user):
        for i in range(1, 31):
            create_record(
                creator=member.user,
                identifier='sample-record-' + str(i),
                title='Sample record ' + str(i),
                description='This is a sample record.',
                visibility='private' if i <= 15 else 'public',
                extras=[
                    {
                        'key': 'sample_key',
                        'value': 'sample_value',
                        'type': 'str',
                        'unit': None,
                    },
                    {
                        'key': 'another_sample_key',
                        'value': 3.14159265359,
                        'type': 'float',
                        'unit': 'cm',
                    },
                ],
                tags=['sample tag', 'sample record tag'],
            )

        for i in range(1, 31):
            create_collection(
                creator=member.user,
                identifier='sample-collection-' + str(i),
                title='Sample collection ' + str(i),
                description='This is a sample collection.',
                visibility='private' if i <= 15 else 'public',
                tags=['sample tag', 'sample collection tag'],
            )

        for i in range(1, 31):
            create_group(
                creator=member.user,
                identifier='sample-group-' + str(i),
                title='Sample group ' + str(i),
                description='This is a sample group.',
                visibility='private' if i <= 15 else 'public',
            )

    _db.session.commit()
    success('Setup complete')
