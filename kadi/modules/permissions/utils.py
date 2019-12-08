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


def add_role(subject, tablename, object_id, role_name):
    roles = subject.roles.filter_by(
        object=tablename,
        object_id=object_id,
    )

    if roles.count() > 0:
        return False

    role = Role.query.filter_by(
        object=tablename,
        object_id=object_id,
        name=role_name,
    ).first()

    if not role:
        raise ValueError('A role with that name does not exist.')

    subject.roles.append(role)
    return True


def remove_role(subject, tablename, object_id):
    roles = subject.roles.filter_by(
        object=tablename,
        object_id=object_id,
    )

    if roles.count() == 0:
        return False

    # In certain circumstances (e.g. merging users), a user may have different
    # roles for the same object, so just delete all.
    for role in roles:
        subject.roles.remove(role)
    return True


def get_user_roles(tablename, object_id=None, user_ids=None):
    user_roles = db.session.query(User, Role) \
        .join(User.roles) \
        .filter(Role.object == tablename)

    if object_id:
        user_roles = user_roles.filter(Role.object_id == object_id)

    if user_ids:
        user_roles = user_roles.filter(User.id.in_(user_ids))

    return user_roles.order_by(User.id)


def get_group_roles(tablename, object_id=None, group_ids=None):
    group_roles = db.session.query(Group, Role) \
        .join(Group.roles) \
        .filter(Role.object == tablename, Group.state == 'active')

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
