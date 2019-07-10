from flask_migrate import downgrade, upgrade
import pytest

from kadi.app import create_app
from kadi.ext.db import db as _db
from kadi.modules.collections.models import Collection
from kadi.modules.groups.models import Group
from kadi.modules.notifications.models import Notification
from kadi.modules.permissions.models import Permission, Role
from kadi.modules.records.models import Chunk, File, Record
from kadi.modules.tasks.models import Task
from kadi.modules.users.models import (
    Identity,
    LDAPIdentity,
    LocalIdentity,
    ShibIdentity,
    User,
)

@pytest.fixture(scope='session')
def app():
    app = create_app(flask_env='testing')
    with app.app_context():
        yield app

@pytest.fixture(scope='session')
def client(app):
    client = app.test_client()
    return client

@pytest.fixture(scope='function')
def db(app):
    # Use the migrations for testing as well.
    upgrade(directory=app.config['MIGRATIONS_DIR'])

    yield _db

    _db.session.close()
    downgrade(directory=app.config['MIGRATIONS_DIR'], revision='base')

@pytest.fixture(scope='function')
def new_user(db):
    created_users = []

    def _new_user(**kwargs):
        user = User(**kwargs)
        db.session.add(user)
        db.session.commit()
        created_users.append(user)
        return user

    yield _new_user

    for user in created_users:
        db.session.delete(user)
