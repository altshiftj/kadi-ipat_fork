# Copyright 2025 Karlsruhe Institute of Technology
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
from kadi.lib.permissions.core import has_permission
from kadi.lib.permissions.core import remove_role
from kadi.lib.permissions.models import Role
from kadi.lib.resources.utils import add_link
from kadi.lib.resources.utils import remove_link
from kadi.lib.resources.views import update_roles
from kadi.modules.collections.core import link_collections
from kadi.modules.collections.models import CollectionVisibility
from kadi.modules.records.core import delete_record


def test_record_link_grants_member_access_to_existing_members(
    dummy_user, new_collection, new_record, new_user
):
    """Test that linking a record grants member-level access to existing members."""
    collection = new_collection()
    record = new_record(creator=dummy_user)
    member = new_user()

    add_role(member, "collection", collection.id, "collaborator")

    assert not has_permission(member, "read", "record", record.id)

    add_link(collection.records, record, user=dummy_user)

    assert has_permission(member, "read", "record", record.id)
    assert not has_permission(member, "update", "record", record.id)
    role = member.roles.filter(
        Role.object == "record", Role.object_id == record.id
    ).one()
    assert role.name == "member"


def test_new_member_gets_member_access_to_existing_collection_records(
    dummy_user, new_collection, new_record, new_user
):
    """Test that new members gain member-level access to existing records."""
    collection = new_collection()
    record = new_record(creator=dummy_user)
    new_member = new_user()

    add_link(collection.records, record, user=dummy_user)

    assert not has_permission(new_member, "read", "record", record.id)

    add_role(new_member, "collection", collection.id, "admin")

    assert has_permission(new_member, "read", "record", record.id)
    assert not has_permission(new_member, "update", "record", record.id)
    role = new_member.roles.filter(
        Role.object == "record", Role.object_id == record.id
    ).one()
    assert role.name == "member"


def test_new_group_member_gets_member_access_to_existing_records(
    dummy_user, new_collection, new_record, new_group
):
    """Test that new group members gain member-level access to existing records."""
    collection = new_collection()
    record = new_record(creator=dummy_user)
    group = new_group()

    add_link(collection.records, record, user=dummy_user)

    assert not has_permission(group, "read", "record", record.id)

    add_role(group, "collection", collection.id, "editor")

    assert has_permission(group, "read", "record", record.id)
    assert not has_permission(group, "update", "record", record.id)
    role = group.roles.filter(
        Role.object == "record", Role.object_id == record.id
    ).one()
    assert role.name == "member"


def test_new_member_does_not_downgrade_existing_record_role(
    dummy_user, new_collection, new_record, new_user
):
    """Test that collection membership does not downgrade existing record roles."""
    collection = new_collection()
    record = new_record(creator=dummy_user)
    member = new_user()

    add_link(collection.records, record, user=dummy_user)
    add_role(member, "record", record.id, "editor")

    add_role(member, "collection", collection.id, "member")

    assert has_permission(member, "update", "record", record.id)
    role = member.roles.filter(
        Role.object == "record", Role.object_id == record.id
    ).one()
    assert role.name == "editor"


def test_member_removal_revokes_default_record_access(
    dummy_user, new_collection, new_record, new_user
):
    """Test that removing a collection role removes default record access."""
    collection = new_collection()
    record = new_record(creator=dummy_user)
    member = new_user()

    add_link(collection.records, record, user=dummy_user)
    add_role(member, "collection", collection.id, "member")

    assert has_permission(member, "read", "record", record.id)

    remove_role(member, "collection", collection.id)

    assert not has_permission(member, "read", "record", record.id)
    assert (
        member.roles.filter(
            Role.object == "record", Role.object_id == record.id
        ).first()
        is None
    )


def test_member_removal_preserves_explicit_record_role(
    dummy_user, new_collection, new_record, new_user
):
    """Test that removing collection role does not remove explicit record role."""
    collection = new_collection()
    record = new_record(creator=dummy_user)
    member = new_user()

    add_link(collection.records, record, user=dummy_user)
    add_role(member, "record", record.id, "editor")
    add_role(member, "collection", collection.id, "member")

    remove_role(member, "collection", collection.id)

    assert has_permission(member, "update", "record", record.id)
    role = member.roles.filter(
        Role.object == "record", Role.object_id == record.id
    ).one()
    assert role.name == "editor"


def test_record_unlink_revokes_default_record_access(
    dummy_user, new_collection, new_record, new_user
):
    """Test that unlinking a record revokes default member-level access."""
    collection = new_collection()
    record = new_record(creator=dummy_user)
    member = new_user()

    add_link(collection.records, record, user=dummy_user)
    add_role(member, "collection", collection.id, "member")

    assert has_permission(member, "read", "record", record.id)

    remove_link(collection.records, record, user=dummy_user)

    assert not has_permission(member, "read", "record", record.id)
    assert (
        member.roles.filter(
            Role.object == "record", Role.object_id == record.id
        ).first()
        is None
    )


def test_record_unlink_preserves_access_from_other_collection(
    dummy_user, new_collection, new_record, new_user
):
    """Test that unlinking from one collection keeps access via another."""
    collection_a = new_collection()
    collection_b = new_collection()
    record = new_record(creator=dummy_user)
    member = new_user()

    add_role(member, "collection", collection_a.id, "member")
    add_role(member, "collection", collection_b.id, "member")

    add_link(collection_a.records, record, user=dummy_user)
    add_link(collection_b.records, record, user=dummy_user)

    remove_link(collection_a.records, record, user=dummy_user)

    assert has_permission(member, "read", "record", record.id)
    role = member.roles.filter(
        Role.object == "record", Role.object_id == record.id
    ).one()
    assert role.name == "member"


def test_record_unlink_preserves_explicit_record_role(
    dummy_user, new_collection, new_record, new_user
):
    """Test that unlinking does not remove explicit record roles."""
    collection = new_collection()
    record = new_record(creator=dummy_user)
    member = new_user()

    add_link(collection.records, record, user=dummy_user)
    add_role(member, "record", record.id, "editor")
    add_role(member, "collection", collection.id, "member")

    remove_link(collection.records, record, user=dummy_user)

    assert has_permission(member, "update", "record", record.id)
    role = member.roles.filter(
        Role.object == "record", Role.object_id == record.id
    ).one()
    assert role.name == "editor"


def test_manual_record_role_removal_preserves_collection_default(
    dummy_user, new_collection, new_record, new_user
):
    """Test that manual record role removal keeps collection-derived access."""
    collection = new_collection()
    record = new_record(creator=dummy_user)
    member = new_user()

    add_link(collection.records, record, user=dummy_user)
    add_role(member, "collection", collection.id, "member")

    update_roles(
        record,
        [{"subject_type": "user", "subject_id": member.id, "role": "editor"}],
        user=dummy_user,
    )

    assert has_permission(member, "update", "record", record.id)

    update_roles(
        record,
        [{"subject_type": "user", "subject_id": member.id, "role": None}],
        user=dummy_user,
    )

    assert has_permission(member, "read", "record", record.id)
    assert not has_permission(member, "update", "record", record.id)
    role = member.roles.filter(
        Role.object == "record", Role.object_id == record.id
    ).one()
    assert role.name == "member"


def test_new_member_does_not_get_access_to_deleted_records(
    dummy_user, new_collection, new_record, new_user
):
    """Test that deleted records do not grant inherited access."""
    collection = new_collection()
    record = new_record(creator=dummy_user)
    member = new_user()

    add_link(collection.records, record, user=dummy_user)
    delete_record(record, user=dummy_user)

    add_role(member, "collection", collection.id, "member")

    assert not has_permission(member, "read", "record", record.id)
    assert (
        member.roles.filter(
            Role.object == "record", Role.object_id == record.id
        ).first()
        is None
    )


def test_public_collection_does_not_grant_record_access(
    dummy_user, new_collection, new_record, new_user
):
    """Test public collections do not grant access to private records."""
    collection = new_collection(visibility=CollectionVisibility.PUBLIC)
    record = new_record(creator=dummy_user)
    viewer = new_user()

    add_link(collection.records, record, user=dummy_user)

    assert not has_permission(viewer, "read", "record", record.id)


def test_child_collection_records_do_not_inherit_permissions(
    dummy_user, new_collection, new_record, new_user
):
    """Test parent collection membership does not grant access to child records."""
    parent = new_collection()
    child = new_collection()
    record = new_record(creator=dummy_user)
    member = new_user()

    add_link(child.records, record, user=dummy_user)
    link_collections(parent, child, user=dummy_user)
    add_role(member, "collection", parent.id, "member")

    assert not has_permission(member, "read", "record", record.id)
    assert (
        member.roles.filter(
            Role.object == "record", Role.object_id == record.id
        ).first()
        is None
    )
