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
from kadi.lib.resources.utils import remove_link
from kadi.lib.resources.views import copy_roles
from kadi.modules.permissions.models import Role
from kadi.modules.permissions.utils import add_role


def test_add_link(dummy_collection, dummy_record, dummy_user, new_user):
    """Test if linking two resources works correctly."""
    user = new_user()

    with pytest.raises(KadiPermissionError):
        add_link(dummy_record.collections, dummy_collection, user=user)

    assert add_link(dummy_record.collections, dummy_collection, user=dummy_user)
    assert dummy_record.collections[0].id == dummy_collection.id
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


def test_views_copy_roles(dummy_record, dummy_user, new_record, new_user):
    """Test if copying roles in view functions works correctly."""
    user = new_user()
    record = new_record(creator=user)

    user_role_query = dummy_user.roles.filter(
        Role.object == "record", Role.object_id == record.id
    )

    copy_roles(record, None)
    assert user_role_query.first() is None

    copy_roles(record, dummy_record.id)
    assert user_role_query.first() is None

    # Give the user permission to read the record to copy the roles from. Then check if
    # the dummy user is "admin" in the new record.
    add_role(user, "record", dummy_record.id, "member")
    copy_roles(record, dummy_record.id)

    user_role = user_role_query.first()
    assert user_role is not None and user_role.name == "admin"
