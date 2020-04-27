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


from kadi.lib.exceptions import KadiPermissionError
from kadi.modules.permissions.core import has_permission
from kadi.modules.permissions.utils import (
    add_role,
    get_group_roles,
    get_user_roles,
)

from .utils import add_link


def add_links(model, relationship, resource_ids):
    """Convenience function to link multiple resources together.

    For use in view functions offering bulk operations (e.g. by using a form
    allowing multiple selections).

    Uses :func:`kadi.lib.resources.utils.add_link` but silently ignores any
    errors.

    :param model: The model of which the resources to append are instances of,
        one of :class:`.Record`, :class:`.Collection` or :class:`.Group`.
    :param relationship: The many-to-many relationship to append the new
        resources to. Should be an instance of
        ``sqlalchemy.orm.dynamic.AppenderBaseQuery``.
    :param resource_ids: A list of resource IDs that should be linked referring
        to instances of the given model.
    """
    resources = model.query.filter(
        model.id.in_(resource_ids),
        model.state == 'active',
    )

    for resource in resources:
        try:
            add_link(relationship, resource)
        except KadiPermissionError:
            pass


def add_roles(model, subject_ids, resource, role_name):
    """Covenience function to add an existing role to multiple users or groups.

    For use in view functions offering bulk operations (e.g. by using a form
    allowing multiple selections).

    Uses :func:`kadi.modules.permissions.utils.add_role` but silently ignores
    any errors.

    :param model: The model of the subject, one of :class:`.User` or
        :class:`.Group`.
    :param subject_ids: A list of subject IDs that the role should be added to.
    :param resource: The resource the role refers to, an instance of
        :class:`.Record`, :class:`.Collection` or :class:`.Group`.
    :param role_name: The name of the role to add.
    """
    subjects = model.query.filter(model.id.in_(subject_ids))

    # If the results contain the creator of a resource, nothing will happen as
    # they have a role already (which can only be changed via API which in turn
    # disallows it).
    for subject in subjects:
        try:
            add_role(
                subject,
                resource.__tablename__,
                resource.id,
                role_name,
            )
        except ValueError:
            pass


def copy_roles(obj, object_id):
    """Copy the roles of another resource.

    :param obj: The object that the new roles should refer to. An instance of
        :class:`.Record`, :class:`.Collection` or :class:`.Group`.
    :param object_id: The ID of the object to copy the roles from. The type of
        this object will always be the same than the one of ``obj``.
    """
    object_name = obj.__tablename__

    if (object_id is not None
            and has_permission(obj.creator, 'read', object_name, object_id)):

        user_roles_query = get_user_roles(object_name, object_id=object_id)
        for user, role in user_roles_query:
            add_role(user, role.object, obj.id, role.name)

        group_roles_query = get_group_roles(object_name, object_id=object_id)
        for group, role in group_roles_query:
            add_role(group, role.object, obj.id, role.name)
