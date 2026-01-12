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
from flask import current_app
from sqlalchemy.dialects.postgresql import JSONB

from kadi.ext.db import db
from kadi.lib.db import SimpleTimestampMixin
from kadi.lib.db import composite_index
from kadi.lib.db import escape_like
from kadi.lib.permissions.core import _ensure_record_role
from kadi.lib.permissions.core import add_role
from kadi.lib.permissions.core import remove_role
from kadi.lib.permissions.models import Role
from kadi.lib.permissions.models import RoleRuleType
from kadi.lib.utils import SimpleReprMixin
from kadi.modules.collections.models import Collection
from kadi.modules.records.models import Record


class CollectionRecordRule(SimpleReprMixin, SimpleTimestampMixin, db.Model):
    """Model to represent collection record permission rules."""

    class Meta:
        """Container to store meta class attributes."""

        representation = ["id", "collection_id", "owner_id", "role_name", "type"]

    __tablename__ = "collection_record_rule"

    __table_args__ = (composite_index(__tablename__, "collection_id", "owner_id"),)

    id = db.Column(db.Integer, primary_key=True)

    collection_id = db.Column(
        db.Integer, db.ForeignKey("collection.id"), nullable=False
    )

    owner_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)

    role_name = db.Column(db.Text, nullable=False)

    type = db.Column(db.Text, nullable=False)

    condition = db.Column(JSONB, nullable=False)

    collection = db.relationship("Collection")

    owner = db.relationship("User")

    @classmethod
    def create(cls, *, collection_id, owner_id, role_name, rule_type, condition):
        """Create a new collection record rule and add it to the session."""
        rule = cls(
            collection_id=collection_id,
            owner_id=owner_id,
            role_name=role_name,
            type=rule_type,
            condition=condition,
        )
        db.session.add(rule)
        return rule


def create_collection_record_rule(
    *, collection, member, role_name, identity_type, pattern, retroactive=False
):
    """Create a collection record rule scoped to the member's records."""
    provider_config = current_app.config["AUTH_PROVIDERS"].get(identity_type)
    if provider_config is None:
        return None

    if role_name not in Record.Meta.permissions["roles"]:
        return None

    condition = {"identity_type": identity_type, "pattern": str(pattern)}
    rule = CollectionRecordRule.create(
        collection_id=collection.id,
        owner_id=member.id,
        role_name=role_name,
        rule_type=RoleRuleType.USERNAME,
        condition=condition,
    )

    if retroactive:
        _apply_collection_record_rule_retroactive(rule, collection, member)

    return rule


def apply_collection_record_rules_for_link(collection, record):
    """Apply collection record rules to a newly linked record."""
    rules = CollectionRecordRule.query.filter_by(
        collection_id=collection.id, owner_id=record.user_id
    )

    for rule in rules:
        _apply_collection_record_rule(rule, record)


def apply_collection_record_rules_for_subject(record, user, collection_ids=None):
    """Apply collection record rules to a specific user for a record."""
    if collection_ids is None:
        collection_ids = [
            row.id for row in record.collections.with_entities(Collection.id)
        ]

    if not collection_ids:
        return

    rules = CollectionRecordRule.query.filter(
        CollectionRecordRule.collection_id.in_(collection_ids),
        CollectionRecordRule.owner_id == record.user_id,
    )

    for rule in rules:
        _apply_collection_record_rule(rule, record, user=user)


def _apply_collection_record_rule_retroactive(rule, collection, member):
    records = collection.records.filter(Record.user_id == member.id)

    for record in records:
        _apply_collection_record_rule(rule, record)


def _apply_collection_record_rule(rule, record, user=None):
    if rule.type != RoleRuleType.USERNAME:
        return

    identity_type = rule.condition.get("identity_type")
    provider_config = current_app.config["AUTH_PROVIDERS"].get(identity_type)

    if provider_config is None:
        return

    pattern = rule.condition.get("pattern", "")
    pattern = escape_like(pattern).replace("*", "%")

    identity_class = provider_config["identity_class"]
    identities_query = identity_class.query.filter(
        identity_class.username.like(pattern)
    )

    if user is not None:
        identity = identities_query.filter(identity_class.user_id == user.id).first()
        if identity is not None:
            _ensure_record_role(identity.user, record, rule.role_name)
    else:
        for identity in identities_query:
            _ensure_record_role(identity.user, record, rule.role_name)


def collection_record_rule_matches_user(rule, user):
    """Check whether a collection record rule matches a specific user."""
    if rule.type != RoleRuleType.USERNAME:
        return False

    identity_type = rule.condition.get("identity_type")
    provider_config = current_app.config["AUTH_PROVIDERS"].get(identity_type)

    if provider_config is None:
        return False

    pattern = rule.condition.get("pattern", "")
    pattern = escape_like(pattern).replace("*", "%")

    identity_class = provider_config["identity_class"]
    identity = identity_class.query.filter(
        identity_class.user_id == user.id,
        identity_class.username.like(pattern),
    ).first()

    return identity is not None


def remove_collection_record_rule_effects(rule, collection=None):
    """Remove record roles that were granted by a collection record rule."""
    if rule.type != RoleRuleType.USERNAME:
        return

    identity_type = rule.condition.get("identity_type")
    provider_config = current_app.config["AUTH_PROVIDERS"].get(identity_type)
    if provider_config is None:
        return

    collection = (
        collection
        if collection is not None
        else Collection.query.get_active(rule.collection_id)
    )
    if collection is None:
        return

    pattern = rule.condition.get("pattern", "")
    pattern = escape_like(pattern).replace("*", "%")

    identity_class = provider_config["identity_class"]
    identities = identity_class.query.filter(
        identity_class.username.like(pattern)
    ).all()

    if not identities:
        return

    records = collection.records.filter(Record.user_id == rule.owner_id).all()

    if not records:
        return

    for record in records:
        for identity in identities:
            user = identity.user
            existing_role = user.roles.filter(
                Role.object == "record", Role.object_id == record.id
            ).first()

            if existing_role is None or existing_role.name != rule.role_name:
                continue

            is_member = user.roles.filter(
                Role.object == "collection", Role.object_id == collection.id
            ).first()

            if is_member:
                if rule.role_name != "member":
                    remove_role(user, "record", record.id)
                    add_role(user, "record", record.id, "member")
                continue

            remove_role(user, "record", record.id)
