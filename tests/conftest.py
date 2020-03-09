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


from uuid import uuid4

import pytest

from kadi.app import create_app
from kadi.ext.db import db


@pytest.fixture
def app():
    """Create a new application for testing.

    This fixture will also push a new application context and create all
    database tables. Once finished, the application context and all database
    tables will be dropped.
    """
    app = create_app('testing')

    with app.app_context():
        db.create_all()

        yield app

        # Close the session explicitely, otherwise the database can hang.
        db.session.close()

        tables = list(db.metadata.tables.keys())
        tables = ','.join(['"{}"'.format(table) for table in tables])
        # Force drop all tables regardless of any constraints.
        db.engine.execute('DROP TABLE {} CASCADE'.format(tables))


@pytest.fixture
def client(app):
    """Create a new client for testing requests.

    Depends on the :func:`app` fixture.
    """
    client = app.test_client()
    return client


@pytest.fixture
def new_resource(app):
    """Create a new resource with the minimum required attributes.

    Depends on the :func:`app` fixture.
    """
    def _new_resource(factory, creator, **kwargs):
        identifier = str(uuid4())
        resource = factory(
            creator=creator,
            identifier=identifier,
            title=identifier,
            **kwargs
        )
        db.session.commit()

        return resource

    return _new_resource
