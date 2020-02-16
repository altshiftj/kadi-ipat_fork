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


from flask_migrate import downgrade, upgrade
import pytest

from kadi.app import create_app
from kadi.ext.db import db as _db
from kadi.modules.accounts.models import User


@pytest.fixture(scope='session')
def app():
    app = create_app('testing')
    with app.app_context():
        yield app


@pytest.fixture(scope='session')
def client(app):
    client = app.test_client()
    return client


@pytest.fixture(scope='function')
def db(app):
    # Use the migrations for testing as well.
    upgrade(directory=app.config['MIGRATIONS_PATH'])

    yield _db

    _db.session.close()
    downgrade(directory=app.config['MIGRATIONS_PATH'], revision='base')


@pytest.fixture(scope='function')
def new_user(db):
    created_users = []

    def _new_user(**kwargs):
        user = User.create(**kwargs)
        db.session.commit()
        created_users.append(user)
        return user

    yield _new_user

    for user in created_users:
        db.session.delete(user)
