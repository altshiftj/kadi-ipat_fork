# Copyright 2021 Karlsruhe Institute of Technology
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
from kadi.lib.resources.utils import add_link
from kadi.modules.collections.core import link_collections
from kadi.modules.collections.utils import get_child_collection_records
from kadi.modules.collections.utils import get_child_collections
from kadi.modules.collections.utils import get_parent_collections
from kadi.modules.permissions.core import add_role


def test_get_parent_collections(dummy_user, new_collection, new_user):
    """Test if parents of collections are determined correctly."""
    user = new_user()
    collection_1 = new_collection()
    collection_2 = new_collection()
    collection_3 = new_collection()

    link_collections(collection_1, collection_2, user=dummy_user)
    link_collections(collection_2, collection_3, user=dummy_user)

    assert get_parent_collections(collection_3, user=dummy_user) == [
        collection_2,
        collection_1,
    ]
    assert not get_parent_collections(collection_3, user=user)

    # Give the new user access to the intermediate collection.
    add_role(user, "collection", collection_2.id, "member")
    assert get_parent_collections(collection_3, user=user) == [collection_2]


def test_get_child_collections(dummy_user, new_collection, new_user):
    """Test if children of collections are determined correctly."""
    user = new_user()
    collection_1 = new_collection()
    collection_2 = new_collection()
    collection_3 = new_collection()

    link_collections(collection_1, collection_2, user=dummy_user)
    link_collections(collection_2, collection_3, user=dummy_user)

    children = get_child_collections(collection_1, user=dummy_user)

    assert len(children) == 2
    assert collection_2 in children
    assert collection_3 in children

    assert not get_child_collections(collection_1, user=user)

    # Give the new user access to the intermediate collection.
    add_role(user, "collection", collection_2.id, "member")
    assert get_child_collections(collection_1, user=user) == [collection_2]


def test_get_child_collection_records(dummy_user, new_collection, new_record, new_user):
    """Test if records of collection hierarchies are determined correctly."""
    user = new_user()
    collection_1 = new_collection()
    collection_2 = new_collection()
    collection_3 = new_collection()
    record_1 = new_record()
    record_2 = new_record()

    link_collections(collection_1, collection_2, user=dummy_user)
    link_collections(collection_2, collection_3, user=dummy_user)
    add_link(collection_1.records, record_1, user=dummy_user)
    add_link(collection_2.records, record_2, user=dummy_user)
    add_link(collection_3.records, record_2, user=dummy_user)

    records = get_child_collection_records(collection_1, user=dummy_user).all()

    assert len(records) == 2
    assert record_1 in records
    assert record_2 in records

    assert not get_child_collection_records(collection_1, user=user).all()

    # Give the new user access to the records only.
    add_role(user, "record", record_1.id, "member")
    add_role(user, "record", record_2.id, "member")

    assert get_child_collection_records(collection_1, user=user).one() == record_1
