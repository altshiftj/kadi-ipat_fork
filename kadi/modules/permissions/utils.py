from .models import Permission, Role
from kadi.ext.db import db
from kadi.lib.db import get_class_by_tablename
from kadi.lib.utils import rgetattr
from kadi.modules.accounts.models import User
from kadi.modules.groups.models import Group


def setup_default_object_permissions(obj, user, user_role):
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

        if name == user_role:
            user.roles.append(role)


def add_role(subject, object_name, object_id, role_name):
    """Add an existing role to a user or group.

    See also :class:`.Role`.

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

    See also :class:`.Role`.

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


def get_user_roles(object_name, object_id=None, user_ids=None):
    user_roles = db.session.query(User, Role) \
        .join(User.roles) \
        .filter(Role.object == object_name)

    if object_id:
        user_roles = user_roles.filter(Role.object_id == object_id)

    if user_ids:
        user_roles = user_roles.filter(User.id.in_(user_ids))

    return user_roles.order_by(User.id)


def get_group_roles(object_name, object_id=None, group_ids=None):
    group_roles = db.session.query(Group, Role) \
        .join(Group.roles) \
        .filter(Role.object == object_name, Group.state == 'active')

    if object_id:
        group_roles = group_roles.filter(Role.object_id == object_id)

    if group_ids:
        group_roles = group_roles.filter(Group.id.in_(group_ids))

    return group_roles.order_by(Group.id)


def get_action_description(action, tablename):
    object_class = get_class_by_tablename(tablename)
    actions = rgetattr(object_class, 'Meta.permissions', {}).get('actions', [])

    for object_action, description in actions:
        if object_action == action:
            return description

    return None


def get_permission_scopes(tablename):
    object_class = get_class_by_tablename(tablename)
    actions = rgetattr(object_class, 'Meta.permissions', {}).get('actions', [])

    global_actions = rgetattr(
        object_class,
        'Meta.permissions',
        {},
    ).get('global_actions', [])

    scopes = []
    for action, _ in actions + global_actions:
        if action not in scopes:
            scopes.append(action)

    return scopes
