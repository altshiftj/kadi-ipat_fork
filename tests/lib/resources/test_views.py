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
from kadi.lib.permissions.core import add_role
from kadi.lib.permissions.models import Role
from kadi.lib.resources.views import add_links
from kadi.lib.resources.views import add_roles
from kadi.lib.resources.views import copy_roles
from kadi.lib.resources.views import remove_roles
from kadi.modules.accounts.models import User
from kadi.modules.accounts.models import UserState
from kadi.modules.collections.models import Collection
from kadi.modules.collections.models import CollectionState
from kadi.modules.groups.models import Group
from kadi.modules.groups.models import GroupState


def test_add_links(dummy_record, dummy_user, new_collection, new_user):
    """Test if adding links in view functions works correctly."""
    valid_collection = new_collection()
    invalid_collection_ids = [
        new_collection(creator=new_user()).id,
        new_collection(state=CollectionState.DELETED).id,
    ]

    add_links(
        dummy_record.collections,
        Collection,
        [valid_collection.id, *invalid_collection_ids, invalid_collection_ids[-1] + 1],
        user=dummy_user,
    )

    assert dummy_record.collections.one().id == valid_collection.id


def test_add_roles(dummy_record, dummy_user, new_group, new_user):
    """Test if adding roles in view functions works correctly."""
    user = new_user()
    invalid_user = new_user()
    invalid_user.state = UserState.INACTIVE

    add_roles(
        User,
        [user.id, invalid_user.id, invalid_user.id + 1],
        dummy_record,
        "member",
        user=dummy_user,
    )

    assert user.roles.filter(Role.object == "record").one().name == "member"
    assert not invalid_user.roles.filter(Role.object == "record").first()

    group = new_group()
    deleted_group = new_group()
    deleted_group.state = GroupState.DELETED
    non_readable_group = new_group(creator=user)

    add_roles(
        Group,
        [
            group.id,
            deleted_group.id,
            non_readable_group.id,
            non_readable_group.id + 1,
        ],
        dummy_record,
        "member",
        user=dummy_user,
    )

    assert group.roles.filter(Role.object == "record").one().name == "member"
    assert not deleted_group.roles.filter(Role.object == "record").first()
    assert not non_readable_group.roles.filter(Role.object == "record").first()


def test_remove_roles(db, dummy_record, dummy_user, new_group, new_user):
    """Test if removing roles in view functions works correctly."""
    user = new_user()
    add_roles(User, [user.id], dummy_record, "member")
    db.session.commit()

    remove_roles(User, [user.id, user.id + 1, dummy_user.id], dummy_record)
    db.session.commit()

    assert not user.roles.filter(Role.object == "record").all()
    assert dummy_user.roles.filter(Role.object == "record").one().name == "admin"

    group = new_group()
    add_roles(Group, [group.id], dummy_record, "member", user=dummy_user)
    db.session.commit()

    remove_roles(Group, [group.id, group.id + 1], dummy_record)
    db.session.commit()

    assert not group.roles.filter(Role.object == "record").all()


def test_copy_roles(dummy_group, dummy_record, dummy_user, new_record, new_user):
    """Test if copying roles in view functions works correctly."""
    user = new_user()
    record = new_record(creator=user)

    # The dummy user and group are the ones that should get the new roles.
    user_role_query = dummy_user.roles.filter(
        Role.object == "record", Role.object_id == record.id
    )
    group_role_query = dummy_group.roles.filter(
        Role.object == "record", Role.object_id == record.id
    )

    # Invalid resource ID.
    copy_roles(record, None)

    assert not user_role_query.all()
    assert not group_role_query.all()

    # Invalid resource ID.
    copy_roles(record, record.id + 1)

    assert not user_role_query.all()
    assert not group_role_query.all()

    # No permissions for the record's creator.
    copy_roles(record, dummy_record.id)

    assert not user_role_query.all()
    assert not group_role_query.all()

    # Give the user permission to read the record to copy the roles from, which includes
    # the dummy user as admin.
    add_role(user, "record", dummy_record.id, "member")
    # Now also include a group permission to the record to copy from, but don't make the
    # group readable by the user that does the copy operation yet.
    add_role(dummy_group, "record", dummy_record.id, "member")
    copy_roles(record, dummy_record.id)

    user_role = user_role_query.one()

    assert user_role.name == "admin"
    assert not group_role_query.all()

    # Give the user permission to read the group, now it should be copied over too with
    # the member role.
    add_role(user, "group", dummy_group.id, "member")
    copy_roles(record, dummy_record.id)

    user_role = user_role_query.one()
    group_role = group_role_query.one()

    assert user_role.name == "admin"
    assert group_role.name == "member"
