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
from kadi.lib.permissions.core import add_role
from kadi.lib.resources.utils import add_link
from kadi.lib.resources.utils import clean_resources
from kadi.lib.resources.utils import get_filtered_resources
from kadi.lib.resources.utils import get_linked_resources
from kadi.lib.resources.utils import purge_resources
from kadi.lib.resources.utils import remove_link
from kadi.lib.resources.utils import search_resources
from kadi.lib.utils import utcnow
from kadi.modules.collections.core import delete_collection
from kadi.modules.collections.models import Collection
from kadi.modules.groups.core import delete_group
from kadi.modules.groups.models import Group
from kadi.modules.records.core import delete_record
from kadi.modules.records.models import Record
from kadi.modules.templates.core import delete_template
from kadi.modules.templates.models import Template


class _SearchCaptureModel:
    last_query = None
    last_sort = None
    last_filter_ids = None

    @classmethod
    def search(cls, query=None, sort=None, filter_ids=None, start=0, end=10):
        cls.last_query = query
        cls.last_sort = sort
        cls.last_filter_ids = filter_ids
        return [], 0


def test_get_filtered_resources(dummy_record, dummy_user):
    """Test if resources are filtered correctly."""
    assert get_filtered_resources(Record, user=dummy_user).one().id == dummy_record.id
    assert (
        get_filtered_resources(Record, user_ids=[dummy_user.id], user=dummy_user)
        .one()
        .id
        == dummy_record.id
    )
    assert not get_filtered_resources(
        Record, visibility="public", user=dummy_user
    ).all()


def test_add_link(dummy_collection, dummy_record, dummy_user, new_user):
    """Test if linking two resources works correctly."""
    user = new_user()

    with pytest.raises(KadiPermissionError):
        add_link(dummy_record.collections, dummy_collection, user=user)

    assert add_link(dummy_record.collections, dummy_collection, user=dummy_user)
    assert dummy_record.collections.one() == dummy_collection
    # This is essentially the same link as before, so it is expected to fail.
    assert not add_link(dummy_collection.records, dummy_record, user=dummy_user)


def test_remove_link(dummy_collection, dummy_record, dummy_user, new_user):
    """Test if unlinking two resources works correctly."""
    user = new_user()
    add_link(dummy_record.collections, dummy_collection, user=dummy_user)

    with pytest.raises(KadiPermissionError):
        remove_link(dummy_record.collections, dummy_collection, user=user)

    assert remove_link(dummy_record.collections, dummy_collection, user=dummy_user)
    assert not dummy_record.collections.all()
    # The second call is expected to fail if the link was removed successfully.
    assert not remove_link(dummy_record.collections, dummy_collection, user=dummy_user)


def test_get_linked_resources(dummy_collection, dummy_record, dummy_user, new_user):
    """Test if determining linked resources works correctly."""
    user = new_user()
    add_link(dummy_record.collections, dummy_collection, user=dummy_user)

    # Check the linked resources of the resource creator.
    linked_resources = get_linked_resources(
        Collection, dummy_record.collections, user=dummy_user
    )
    assert linked_resources.one() == dummy_collection

    linked_resources = get_linked_resources(
        Collection, dummy_record.collections, user=dummy_user, actions=["link"]
    )
    assert linked_resources.one() == dummy_collection

    # Check the linked resources if the given actions are invalid.
    linked_resources = get_linked_resources(
        Collection, dummy_record.collections, user=dummy_user, actions=["invalid"]
    )
    assert not linked_resources.all()

    # Check the linked resources of a user who is not permitted.
    linked_resources = get_linked_resources(
        Collection, dummy_record.collections, user=user
    )
    assert not linked_resources.all()

    # Check the linked resources of a user who is only permitted to read them.
    add_role(user, "collection", dummy_collection.id, "member")

    linked_resources = get_linked_resources(
        Collection, dummy_record.collections, user=user
    )
    assert linked_resources.one() == dummy_collection

    linked_resources = get_linked_resources(
        Collection, dummy_record.collections, user=user, actions=["link"]
    )
    assert not linked_resources.all()


def test_get_linked_resources_with_collection_derived_record_access(
    dummy_user, new_collection, new_record, new_user
):
    """Test linked records are returned via collection-derived access."""
    collection = new_collection()
    record = new_record(creator=dummy_user)
    member = new_user()

    add_link(collection.records, record, user=dummy_user)

    linked_resources = get_linked_resources(Record, collection.records, user=member)
    assert not linked_resources.all()

    add_role(member, "collection", collection.id, "member")

    linked_resources = get_linked_resources(Record, collection.records, user=member)
    assert linked_resources.one() == record


def test_clean_resources(
    monkeypatch, dummy_collection, dummy_group, dummy_record, dummy_template, dummy_user
):
    """Test if cleaning expired, deleted resources works correctly."""
    delete_collection(dummy_collection, user=dummy_user)
    delete_group(dummy_group, user=dummy_user)
    delete_record(dummy_record, user=dummy_user)
    delete_template(dummy_template, user=dummy_user)

    clean_resources()

    assert Collection.query.one()
    assert Group.query.one()
    assert Record.query.one()
    assert Template.query.one()

    monkeypatch.setattr("kadi.lib.resources.utils.const.DELETED_RESOURCES_MAX_AGE", 0)
    clean_resources()

    assert not Collection.query.all()
    assert not Group.query.all()
    assert not Record.query.all()
    assert not Template.query.all()


def test_purge_resources(
    dummy_collection, dummy_group, dummy_record, dummy_template, dummy_user
):
    """Test if purging resources works correctly."""
    delete_collection(dummy_collection, user=dummy_user)
    delete_group(dummy_group, user=dummy_user)
    delete_record(dummy_record, user=dummy_user)

    timestamp = utcnow()

    delete_template(dummy_template, user=dummy_user)

    # Only the template should remain due to the timestamp.
    purge_resources(user=dummy_user, timestamp=timestamp)

    assert not Collection.query.all()
    assert not Group.query.all()
    assert not Record.query.all()
    assert Template.query.one()

    # The template should now be deleted as well.
    purge_resources(user=dummy_user)

    assert not Template.query.all()


def test_search_resources_identifier_contains_only_identifier():
    """Test identifier-only substring search query construction."""
    _SearchCaptureModel.last_query = None

    search_resources(_SearchCaptureModel, identifier_contains="dummy")

    query_dict = _SearchCaptureModel.last_query.to_dict()
    query_str = str(query_dict)

    assert "match" in query_dict
    assert "identifier" in query_str
    assert "title" not in query_str
    assert "plain_description" not in query_str


def test_search_resources_identifier_contains_short_query_prefix():
    """Test identifier-only short query uses prefix semantics."""
    _SearchCaptureModel.last_query = None

    search_resources(_SearchCaptureModel, identifier_contains="ab")

    query_dict = _SearchCaptureModel.last_query.to_dict()
    query_str = str(query_dict)

    assert "match_phrase_prefix" in query_dict
    assert "identifier" in query_str
    assert "title" not in query_str
    assert "plain_description" not in query_str
