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


from kadi.ext.db import db
from kadi.lib.db import get_class_by_tablename
from kadi.lib.utils import rgetattr
from kadi.modules.accounts.models import User
from kadi.modules.groups.models import Group

from .models import Permission, Role


def setup_default_object_permissions(obj, user, role_name):
    """Setup the default permissions of an object for a user.

    Will create all possible permissions (with the corresponding actions) and
    roles for the object first.

    :param obj: The object that the user should get the permissions for.
    :param user: The user that should get the permissions.
    :param role_name: The name of the role the user should receive, which has
        to be one of the possible roles of the given object.
    """
    permissions = {}
    for action, _ in obj.Meta.permissions['actions']:
        permission = Permission.create(
            action=action,
            object=obj.__tablename__,
            object_id=obj.id,
        )
        permissions[action] = permission

    for name, actions in obj.Meta.permissions['roles']:
        role = Role.create(
            name=name,
            object=obj.__tablename__,
            object_id=obj.id,
        )
        for action in actions:
            role.permissions.append(permissions[action])

        if name == role_name:
            user.roles.append(role)


def setup_global_permissions(object_name):
    """Setup all permissions corresponding to global actions of an object.

    :param object_name: The type of object the permissions should be created
        for.
    """
    model = get_class_by_tablename(object_name)

    actions = rgetattr(model, 'Meta.permissions', {}).get('global_actions', {})
    for action, _ in actions:
        permission = Permission.query \
            .filter_by(action=action, object=object_name, object_id=None) \
            .first()

        if not permission:
            permission = Permission.create(action=action, object=object_name)


def add_role(subject, object_name, object_id, role_name):
    """Add an existing role to a user or group.

    :param subject: The user or group.
    :param object_name: The type of object the role refers to.
    :param object_id: The ID of the object.
    :param role_name: The name of the role.
    :return: ``True`` if the role was added successfully, ``False`` if the
        subject already has a role related to the given object.
    :raises ValueError: If no role with the given arguments exists.
    """
    roles = subject.roles.filter_by(
        object=object_name,
        object_id=object_id,
    )

    if roles.count() > 0:
        return False

    role = Role.query.filter_by(
        object=object_name,
        object_id=object_id,
        name=role_name,
    ).first()

    if not role:
        raise ValueError()

    subject.roles.append(role)
    return True


def remove_role(subject, object_name, object_id):
    """Remove an existing role of a user or group.

    Generally, only one role should exist per object instance which is why no
    role name needs to be given. As in certain circumstances (e.g. merging two
    users) a subject may have different roles, all roles related to the given
    object will be removed.

    :param subject: The user or group.
    :param object_name: The type of object the role refers to.
    :param object_id: The ID of the object.
    :return: ``True`` if the role was removed successfully, ``False`` if there
        was no role to remove.
    """
    roles = subject.roles.filter_by(
        object=object_name,
        object_id=object_id,
    )

    if roles.count() == 0:
        return False

    for role in roles:
        subject.roles.remove(role)

    return True


def get_user_roles(object_name, object_id=None):
    """Get all users and roles for a specific object or object type.

    :param object_name: The type of the object.
    :param object_id: (optional) The ID of a specific object.
    :return: The users and corresponding roles of the object(s) as query
        object.
    """
    user_roles_query = db.session.query(User, Role) \
        .join(User.roles) \
        .filter(Role.object == object_name)

    if object_id:
        user_roles_query = user_roles_query.filter(Role.object_id == object_id)

    return user_roles_query


def get_group_roles(object_name, object_id=None):
    """Get all groups and roles for a specific object or object type.

    :param object_name: The type of the object.
    :param object_id: (optional) The ID of a specific object.
    :return: The groups and corresponding roles of the object(s) as query
        object.
    """
    group_roles_query = db.session.query(Group, Role) \
        .join(Group.roles) \
        .filter(Role.object == object_name, Group.state == 'active')

    if object_id:
        group_roles_query = group_roles_query \
            .filter(Role.object_id == object_id)

    return group_roles_query


def get_object_roles(object_name):
    """Get all possible roles and corresponding permissions of an object type.

    :param object_name: The type of the object.
    :return: A list of dictionaries in the following form:

        .. code-block:: python3

            [
                {
                    'name': 'admin',
                    'permissions': [
                        {
                            'action': 'read,
                            'description': 'Read this resource.',
                        }
                    ]
                }
            ]
    """
    model = get_class_by_tablename(object_name)

    roles = [{
        'name': role,
        'permissions': [{
            'action': action,
            'description': get_action_description(action, object_name)
        } for action in actions],
    } for role, actions in model.Meta.permissions['roles']]

    return roles


def get_action_description(action, object_name):
    """Get the description of an action corresponding to a specific permission.

    :param action: The name of the action.
    :param object_name: The type of the object the action belongs to.
    :return: The description or ``None`` if no suitable action or no model
        correspondong to the object type could be found.
    """
    model = get_class_by_tablename(object_name)
    actions = rgetattr(model, 'Meta.permissions', {}).get('actions', [])

    for object_action, description in actions:
        if object_action == action:
            return description

    return None
