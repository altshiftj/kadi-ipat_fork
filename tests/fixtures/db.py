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


import pytest

from kadi.ext.db import db as database
from kadi.modules.accounts.providers import LocalProvider
from kadi.modules.collections.core import create_collection
from kadi.modules.groups.core import create_group
from kadi.modules.permissions.utils import setup_system_role
from kadi.modules.records.core import create_record


@pytest.fixture(scope='session')
def _db(app):
    with app.app_context():
        database.create_all()

        for role_name in app.config['SYSTEM_ROLES']:
            setup_system_role(role_name)

        database.session.commit()

    yield database

    with app.app_context():
        # Close the session explicitely, otherwise the database can hang.
        database.session.close()

        tables = list(database.metadata.tables.keys())
        tables = ','.join(['"{}"'.format(table) for table in tables])
        # Force drop all tables regardless of any constraints.
        database.engine.execute('DROP TABLE {} CASCADE'.format(tables))


@pytest.fixture(autouse=True)
def db(_db, monkeypatch):
    """Fixture to create a new temporary database.

    All changes will be rolled back after each test.

    Executed automatically for each test.
    """
    monkeypatch.setattr(_db.session, 'commit', _db.session.flush)

    yield _db

    _db.session.rollback()


@pytest.fixture
def new_user(app, db, new_resource, login=False):
    """Fixture to create a new local user.

    Attributes default to:

        * username:    'user_<count>' (<count> will reset to 0 for each test)
        * email:       '<username>@example.com'
        * password:    '<username>'
        * displayname: '<username>'
        * system_role: default role of local authentication provider
    """
    user_count = 0

    def _new_user(username=None, email=None, password=None, displayname=None,
                  system_role=None):
        nonlocal user_count

        username = (username if username is not None else
                    'user_{}'.format(str(user_count)))
        email = (email if email is not None else
                 '{}@example.com'.format(username))
        password = password if password is not None else username
        displayname = displayname if displayname is not None else username

        user_count += 1

        identity = LocalProvider.register(
            username=username,
            email=email,
            password=password,
            displayname=username,
            system_role=system_role,
        )
        db.session.commit()

        return identity.user

    yield _new_user


@pytest.fixture
def new_resource(app, db):
    """Fixture to create a new resource (record, collection or group).

    Required attributes default to:

        * identifier: '<count>' (<count> will reset to 0 for each test)
        * title:      '<identifier>'
    """
    factories = {
        'collection': create_collection,
        'group': create_group,
        'record': create_record,
    }

    resource_count = 0

    def _new_resource(model, creator, **kwargs):
        nonlocal resource_count

        identifier = str(resource_count)
        resource_count += 1

        resource = factories[model.__tablename__](
            creator=creator,
            identifier=identifier,
            title=identifier,
            **kwargs
        )
        db.session.commit()

        return resource

    yield _new_resource
