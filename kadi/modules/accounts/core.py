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
from sqlalchemy.inspection import inspect

from .models import User
from .utils import delete_user_image
from kadi.ext.db import db
from kadi.lib.db import get_class_by_tablename
from kadi.lib.db import is_many_relationship
from kadi.lib.permissions.core import remove_role
from kadi.lib.permissions.core import set_system_role
from kadi.lib.permissions.models import Role
from kadi.modules.collections.core import purge_collection
from kadi.modules.groups.core import purge_group
from kadi.modules.records.core import purge_record
from kadi.modules.templates.core import purge_template


def purge_user(user):
    """Purge an existing user.

    This will completely delete the user and all their resources from the database.

    Note that this function issues one or more database commits.

    :param user: The user to purge.
    """
    delete_user_image(user)

    for record in user.records:
        purge_record(record)

    for collection in user.collections:
        purge_collection(collection)

    for template in user.templates:
        purge_template(template)

    for group in user.groups:
        purge_group(group)

    # We need to remove the reference to the latest identity separately because of the
    # cyclic user/identity reference.
    user.identity = None
    db.session.commit()

    # Also delete all users that may have been merged into the user to delete. These
    # users should not be referenced anywhere anymore.
    for merged_user in User.query.filter(User.new_user_id == user.id):
        db.session.delete(merged_user)

    db.session.delete(user)
    db.session.commit()


def merge_users(primary_user, secondary_user):
    """Merge two users together.

    This will migrate the ownership of all identities, resources and permissions from
    the secondary user to the primary user. The primary user will then be able to log in
    using both identities.

    :param primary_user: The primary user to merge the secondary user into.
    :param secondary_user: The secondary user to merge into the primary user.
    """
    if primary_user == secondary_user:
        return

    prev_system_role = primary_user.roles.filter(
        Role.object.is_(None), Role.object_id.is_(None)
    ).first()

    # Migrate all many-relationships, except for permissions and roles.
    for relationship in inspect(User).relationships.keys():
        if is_many_relationship(User, relationship) and relationship not in [
            "permissions",
            "roles",
        ]:
            # Note that this way of updating won't trigger the automatic timestamp
            # updates.
            getattr(secondary_user, relationship).update({"user_id": primary_user.id})

    # Migrate all permissions (even though these are currently still unused).
    for permission in secondary_user.permissions:
        if permission not in primary_user.permissions:
            primary_user.permissions.append(permission)

    secondary_user.permissions = []

    # Migrate all roles. In case both users have different roles for the same resource,
    # the primary user could now have multiple of such roles. Since roles are simply
    # groupings of permissions and only the permissions themselves are checked, this
    # does not really matter and would be resolved once a role is changed again. A
    # special case is the creator's role, which cannot be changed, so we handle it
    # separately.
    for role in secondary_user.roles:
        if role.object is not None:
            model = get_class_by_tablename(role.object)
            object_instance = model.query.get(role.object_id)

            if object_instance is None:
                continue

            # Don't migrate the role of the secondary user in this case, as the primary
            # user should already have an "admin" role.
            if object_instance.creator == primary_user:
                continue

            # Remove the role of the primary user in this case, so only the "admin" role
            # of the secondary user will be left after the migration.
            if object_instance.creator == secondary_user:
                remove_role(
                    primary_user, role.object, role.object_id, update_timestamp=False
                )

        if role not in primary_user.roles:
            primary_user.roles.append(role)

    secondary_user.roles = []

    # Make sure the primary user only has the system role they already had before.
    set_system_role(primary_user, prev_system_role.name)

    # Delete the profile image of the secondary user.
    delete_user_image(secondary_user)

    # Finally, remove the reference of the secondary user's latest identity and set the
    # ID of the primary user as the secondary user's new user ID, marking the secondary
    # user as merged.
    secondary_user.identity = None
    secondary_user.new_user_id = primary_user.id
