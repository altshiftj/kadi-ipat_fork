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

from kadi.lib.exceptions import KadiPermissionError
from kadi.lib.resources.utils import add_link
from kadi.lib.tags.models import Tag
from kadi.modules.permissions.core import add_role
from kadi.modules.records.core import create_record
from kadi.modules.records.core import create_record_link
from kadi.modules.records.core import delete_record
from kadi.modules.records.core import purge_record
from kadi.modules.records.core import restore_record
from kadi.modules.records.core import update_record
from kadi.modules.records.core import update_record_link
from kadi.modules.records.models import Record
from kadi.modules.records.models import TemporaryFile


def test_create_record(dummy_license, dummy_user):
    """Test if records are created correctly."""
    record = create_record(
        creator=dummy_user,
        identifier="test",
        title="test",
        type="test",
        description="# test",
        license=dummy_license.name,
        extras=[{"type": "str", "key": "sample_key", "value": "sample_value"}],
        visibility="private",
        tags=["test"],
    )

    assert Record.query.filter_by(identifier="test").one() == record
    assert record.plain_description == "test"
    assert record.license == dummy_license
    assert record.revisions.count() == 1
    assert Tag.query.filter_by(name="test").one()
    assert dummy_user.roles.filter_by(
        name="admin", object="record", object_id=record.id
    ).one()


def test_update_record(dummy_record, user_context):
    """Test if records are updated correctly."""
    with user_context():
        update_record(
            dummy_record, description="# test", license="invalid", tags=["test"]
        )

        assert dummy_record.plain_description == "test"
        assert dummy_record.license is None
        assert dummy_record.revisions.count() == 2
        assert Tag.query.filter_by(name="test").one()


def test_delete_record(dummy_record, user_context):
    """Test if records are deleted correctly."""
    with user_context():
        delete_record(dummy_record)

        assert dummy_record.state == "deleted"
        assert dummy_record.revisions.count() == 2


def test_restore_record(dummy_record, user_context):
    """Test if records are restored correctly."""
    with user_context():
        delete_record(dummy_record)
        restore_record(dummy_record)

        assert dummy_record.state == "active"
        assert dummy_record.revisions.count() == 3


def test_purge_record(
    db,
    dummy_collection,
    dummy_file,
    dummy_record,
    dummy_upload,
    dummy_user,
    new_user,
    user_context,
    new_record,
):
    """Test if records are purged correctly."""
    with user_context():
        user = new_user()
        record = new_record()

        add_role(user, "record", dummy_record.id, "member")
        add_link(dummy_record.collections, dummy_collection)
        create_record_link("test", dummy_record, record)
        TemporaryFile.create(
            creator=dummy_user, record=dummy_record, name="test.txt", size=0
        )
        db.session.commit()

        purge_record(dummy_record)
        db.session.commit()

        assert Record.query.get(dummy_record.id) is None
        # Only the system role should remain.
        assert user.roles.count() == 1


def test_create_record_link(dummy_user, new_record, new_user):
    """Test if record links are created correctly."""
    name = "test"
    record_1 = new_record()
    record_2 = new_record()

    with pytest.raises(KadiPermissionError):
        create_record_link(name, record_1, record_2, user=new_user())

    with pytest.raises(ValueError) as e:
        create_record_link(name, record_1, record_1, user=dummy_user)
        assert str(e) == "Cannot link record with itself."

    assert create_record_link(name, record_1, record_2, user=dummy_user).name == name

    with pytest.raises(ValueError) as e:
        create_record_link(name, record_1, record_2, user=dummy_user)
        assert str(e) == "Link already exists."


def test_update_record_link(dummy_user, new_record, new_user):
    """Test if record links are updated correctly."""
    record_1 = new_record()
    record_2 = new_record()

    record_link = create_record_link("test", record_1, record_2, user=dummy_user)
    create_record_link("test2", record_1, record_2, user=dummy_user)

    with pytest.raises(KadiPermissionError):
        update_record_link(record_link, "test2", user=new_user())

    with pytest.raises(ValueError):
        update_record_link(record_link, "test2", user=dummy_user)

    update_record_link(record_link, "test3", user=dummy_user)
    assert record_link.name == "test3"
