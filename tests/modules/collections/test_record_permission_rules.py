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

import kadi.lib.constants as const
from kadi.lib.permissions.core import add_role
from kadi.lib.permissions.core import has_permission
from kadi.lib.permissions.models import Role
from kadi.lib.resources.utils import add_link
from kadi.lib.web import url_for
from kadi.modules.collections.permissions import create_collection_record_rule
from tests.utils import check_api_response


def test_collection_record_rule_applies_on_record_link(
    dummy_user, new_collection, new_record, new_user
):
    """Test that a rule applies when a record is linked by the rule owner."""
    collection = new_collection()
    record = new_record(creator=dummy_user)
    target_user = new_user(username="rule_target")
    other_user = new_user(username="other_user")

    create_collection_record_rule(
        collection=collection,
        member=dummy_user,
        role_name="collaborator",
        identity_type=const.AUTH_PROVIDER_TYPE_LOCAL,
        pattern="rule*",
    )

    add_link(collection.records, record, user=dummy_user)

    assert has_permission(target_user, "link", "record", record.id)
    assert not has_permission(target_user, "update", "record", record.id)
    assert not has_permission(other_user, "read", "record", record.id)

    role = target_user.roles.filter(
        Role.object == "record", Role.object_id == record.id
    ).one()
    assert role.name == "collaborator"


def test_collection_record_rule_applies_retroactively(
    dummy_user, new_collection, new_record, new_user
):
    """Test that retroactive rules apply to existing linked records."""
    collection = new_collection()
    record = new_record(creator=dummy_user)
    target_user = new_user(username="rule_target")

    add_link(collection.records, record, user=dummy_user)

    assert not has_permission(target_user, "read", "record", record.id)

    create_collection_record_rule(
        collection=collection,
        member=dummy_user,
        role_name="member",
        identity_type=const.AUTH_PROVIDER_TYPE_LOCAL,
        pattern="rule*",
        retroactive=True,
    )

    assert has_permission(target_user, "read", "record", record.id)


def test_collection_record_rule_scoped_to_rule_owner_records(
    dummy_user, new_collection, new_record, new_user
):
    """Test that rules only apply to records linked by the rule owner."""
    collection = new_collection()
    other_member = new_user(username="other_member")
    target_user = new_user(username="rule_target")
    owner_record = new_record(creator=dummy_user)
    other_record = new_record(creator=other_member)

    add_role(other_member, "collection", collection.id, "member")

    create_collection_record_rule(
        collection=collection,
        member=dummy_user,
        role_name="collaborator",
        identity_type=const.AUTH_PROVIDER_TYPE_LOCAL,
        pattern="rule*",
    )

    add_link(collection.records, owner_record, user=dummy_user)
    add_link(collection.records, other_record, user=other_member)

    assert has_permission(target_user, "link", "record", owner_record.id)
    assert not has_permission(target_user, "read", "record", other_record.id)


def test_remove_collection_record_rule_cleans_roles(
    client, user_session, dummy_collection, dummy_user, new_record, new_user
):
    """Test that removing a collection record rule cleans derived record roles."""
    record = new_record(creator=dummy_user)
    target_user = new_user(username="rule_target")

    rule = create_collection_record_rule(
        collection=dummy_collection,
        member=dummy_user,
        role_name="member",
        identity_type=const.AUTH_PROVIDER_TYPE_LOCAL,
        pattern="rule*",
    )

    add_link(dummy_collection.records, record, user=dummy_user)

    assert target_user.roles.filter(
        Role.object == "record", Role.object_id == record.id
    ).one()

    with user_session():
        response = client.delete(
            url_for(
                "api.remove_collection_record_rule",
                collection_id=dummy_collection.id,
                rule_id=rule.id,
            )
        )
        check_api_response(response, status_code=204)

    assert (
        target_user.roles.filter(
            Role.object == "record", Role.object_id == record.id
        ).first()
        is None
    )
