# Copyright 2020 Karlsruhe Institute of Technology
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.


import click
from flask import current_app
from flask_migrate import downgrade as downgrade_db, upgrade as upgrade_db

from kadi.cli.main import kadi
from kadi.cli.utils import echo, ensure_not_prod, success, warning
from kadi.ext.db import db as database
from kadi.modules.accounts.providers import LocalProvider
from kadi.modules.collections.core import create_collection
from kadi.modules.groups.core import create_group
from kadi.modules.permissions.utils import setup_system_role
from kadi.modules.records.core import create_record


@kadi.group()
def db():
    """Utility commands for database management."""


@db.command()
@click.argument('revision', default='head')
def upgrade(revision):
    """Upgrade the database schema to a specified revision.

    The default behaviour is to upgrade to the latest revision.
    """
    upgrade_db(
        directory=current_app.config['MIGRATIONS_PATH'],
        revision=revision,
    )

    success('Upgrade completed successfully.')


@db.command()
@click.argument('revision', default='-1')
@click.option('--i-am-sure', is_flag=True)
@ensure_not_prod()
def downgrade(revision, i_am_sure):
    """Downgrade the database schema to a specified revision.

    The default behaviour is to downgrade a single revision.

    Cannot be used in production environments.
    """
    if not i_am_sure:
        warning("This can potentially erase some data of database '{}'. If you"
                " are sure you want to do this, use the flag --i-am-sure."
                .format(current_app.config['SQLALCHEMY_DATABASE_URI']))
        return

    downgrade_db(
        directory=current_app.config['MIGRATIONS_PATH'],
        revision=revision,
    )

    success('Downgrade completed successfully.')


def _initialize_db():
    echo('Initializing database...')

    for role_name in current_app.config['SYSTEM_ROLES']:
        role = setup_system_role(role_name)

        if role is not None:
            echo("Initialized system role '{}'.".format(role_name))

    database.session.commit()


@db.command()
def init():
    """Initialize the database."""
    upgrade_db(
        directory=current_app.config['MIGRATIONS_PATH'],
        revision='head',
    )

    echo()

    _initialize_db()

    success('Initialization completed successfully.')


@db.command()
@click.option('--i-am-sure', is_flag=True)
@ensure_not_prod()
def reset(i_am_sure):
    """Reset and reinitialize the database.

    Cannot be used in production environments.
    """
    if not i_am_sure:
        warning("This will erase all data of database '{}'. If you are sure"
                " you want to do this, use the flag --i-am-sure."
                .format(current_app.config['SQLALCHEMY_DATABASE_URI']))
        return

    downgrade_db(
        directory=current_app.config['MIGRATIONS_PATH'],
        revision='base',
    )
    upgrade_db(
        directory=current_app.config['MIGRATIONS_PATH'],
        revision='head',
    )

    echo()

    _initialize_db()

    success('Reset completed successfully.')


@db.command()
@click.option('--i-am-sure', is_flag=True)
@ensure_not_prod()
def test_data(i_am_sure):
    """Reset the database and setup sample data.

    Cannot be used in production environments.
    """
    if not i_am_sure:
        warning("This will erase all data of database '{}' and replace it with"
                " sample data. If you are sure you want to do this, use the"
                " flag --i-am-sure."
                .format(current_app.config['SQLALCHEMY_DATABASE_URI']))
        return

    downgrade_db(
        directory=current_app.config['MIGRATIONS_PATH'],
        revision='base',
    )
    upgrade_db(
        directory=current_app.config['MIGRATIONS_PATH'],
        revision='head',
    )

    echo()

    _initialize_db()

    echo('\nSetting up sample data...')

    # Set up an admin that can do anything.
    LocalProvider.register(
        username='admin',
        email='admin@example.com',
        displayname='Admin',
        password='admin123',
        system_role='admin',
    )

    # Set up a normal user that can create new resources.
    member = LocalProvider.register(
        username='member',
        email='member@example.com',
        displayname='Member',
        password='member123',
        system_role='member',
    )

    # Setup a guest user with read-only access.
    LocalProvider.register(
        username='guest',
        email='guest@example.com',
        displayname='Guest',
        password='guest123',
        system_role='guest',
    )

    # Setup some more local sample users (with the default system role).
    for i in range(1, 31):
        LocalProvider.register(
            username='user_' + str(i),
            email='user_' + str(i) + '@example.com',
            displayname='User ' + str(i),
            password='user1234',
        )

    # Setup sample resources.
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

    database.session.commit()

    success('Setup completed successfully.')
