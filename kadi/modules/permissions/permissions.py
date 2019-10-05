from functools import wraps

from flask import abort
from flask_login import current_user

from .models import Permission, Role
from kadi.ext.db import db
from kadi.lib.db import get_class_by_tablename, get_class_of_relationship
from kadi.lib.cache import memoize_request
from kadi.lib.flask import get_proxied_object
from kadi.lib.utils import rgetattr
from kadi.modules.accounts.models import User
from kadi.modules.groups.models import Group


def _get_permissions(subject, action, tablename, check_groups=True):
    """Return all permissions of a user or a group.

    Also includes all permissions from the roles of the user or group.

    :return: The permissions query which can be modified further.
    """
    subject = get_proxied_object(subject)

    group_permissions_query = None
    if isinstance(subject, User) and check_groups:
        from kadi.modules.groups.groups import get_user_groups

        group_ids = get_user_groups(subject).with_entities(Group.id)

        # Regular permissions.
        group_permissions_query = subject.permissions \
            .filter(
                Group.id.in_(group_ids),
                Permission.action == action,
                Permission.object == tablename,
            )

        # Role permissions.
        group_permissions_query = group_permissions_query.union(
            Permission.query \
                .join(User.groups) \
                .join(Group.roles) \
                .join(Role.permissions) \
                .filter(
                    Group.id.in_(group_ids),
                    Permission.action == action,
                    Permission.object == tablename,
                )
            )

    # Regular permissions.
    permissions_query = subject.permissions \
        .filter_by(action=action, object=tablename)

    # Role permissions.
    permissions_query = permissions_query.union(
            Permission.query \
                .join(subject.__class__.roles) \
                .join(Role.permissions) \
                .filter(
                    Permission.action == action,
                    Permission.object == tablename,
                    subject.__class__.id == subject.id,
                )
        )

    if group_permissions_query:
        permissions_query = permissions_query.union(group_permissions_query)

    return permissions_query


def permission_required(action, tablename, object_id_identifier,
                        status_code=403):
    """Adds more fine grained permissions to a view function beyond a user
       being logged in or not.
    """
    def decorator(func):
        @wraps(func)
        def decorated_view(*args, **kwargs):
            # Always return 404 to anonymous users.
            if not current_user.is_authenticated:
                abort(404)
            if object_id_identifier:
                if object_id_identifier not in kwargs:
                    abort(status_code)
                object_id = kwargs[object_id_identifier]
            else:
                object_id = None

            object_class = get_class_by_tablename(tablename)
            if not object_class:
                abort(404)

            if object_id is not None and not object_class.query.get(object_id):
                abort(404)

            if not has_permission(
                        current_user,
                        action,
                        tablename,
                        object_id=object_id,
                    ):
                abort(status_code)
            return func(*args, **kwargs)
        return decorated_view
    return decorator


# TODO: Maybe it would be better to differentiate between not having
# permission and the object not existing (also when having global permissions).
@memoize_request
def has_permission(subject, action, tablename, object_id, check_groups=True,
                   permit_self=True):
    # Check if the object class exists.
    object_class = get_class_by_tablename(tablename)
    if not object_class:
        return False

    # Check global actions.
    permissions = _get_permissions(
        subject,
        action,
        tablename,
        check_groups=check_groups,
    )
    permissions = permissions.filter_by(object_id=None)
    if permissions.first() is not None:
        return True

    if object_id is None:
        return False

    # Check if the object instance exists.
    object_instance = object_class.query.get(object_id)
    if not object_instance:
        return False

    # Check if a user needs permissions for 'himself'.
    subject = get_proxied_object(subject)
    if (permit_self and isinstance(subject, User) and tablename == 'user'
            and subject.id == object_id):
        return True

    # Check default permissions.
    default_permissions = rgetattr(
        object_instance,
        'Meta._default_permissions',
        {},
    )

    if action in default_permissions:
        for attr, val in default_permissions[action].items():
            if attr == getattr(object_class, attr, None):
                return True

    objects = get_permitted_objects(
        subject,
        action,
        tablename,
        check_groups=check_groups,
    )
    return object_instance in objects


def get_permitted_objects(subject, action, tablename, check_groups=True,
                          is_inherited=False):
    # Check if the object class exists.
    object_class = get_class_by_tablename(tablename)
    if not object_class:
        return None

    permissions = _get_permissions(
        subject,
        action,
        tablename,
        check_groups=check_groups,
    )

    # In case of a global permission.
    if permissions.filter_by(object_id=None).first():
        return object_class.query

    # Get objects with fitting default permissions (only if we are not checking
    # for inherited permissions, as those should require explicit permissions).
    default_objects_query = None
    if not is_inherited:
        default_permissions = rgetattr(
            object_class,
            'Meta.default_permissions',
            {},
        )

        if action in default_permissions:
            attrs = []
            for attr, val in default_permissions[action].items():
                attr = getattr(object_class, attr, None)
                attrs.append(attr == val)
            if attrs:
                default_objects_query = object_class.query.filter(*attrs)

    # Get objects for regular permissions.
    object_ids = permissions.with_entities(Permission.object_id)
    objects_query = object_class.query.filter(object_class.id.in_(object_ids))

    if default_objects_query:
        objects_query = objects_query.union(default_objects_query)

    # Check inherited actions.
    for relationship, action in get_inherited_actions(action, tablename):
        relationship_class = get_class_of_relationship(
            object_class,
            relationship,
        )

        # Make sure to only check active objects for inherited permissions.
        inherited_objects_query = get_permitted_objects(
            subject,
            action,
            relationship_class.__tablename__,
            check_groups=check_groups,
            is_inherited=True,
        ) \
        .active() \
        .with_entities(relationship_class.id)

        inherited_objects_query = object_class.query \
            .join(getattr(object_class, relationship)) \
            .filter(relationship_class.id.in_(inherited_objects_query))

        objects_query = objects_query.union(inherited_objects_query)

    return objects_query


def setup_default_object_permissions(obj, user, user_role):
    permissions = {}
    for action, _ in obj.Meta.actions:
        permission = Permission.create(
            action=action,
            object=obj.__tablename__,
            object_id=obj.id,
        )
        permissions[action] = permission

    for name, actions in obj.Meta.roles:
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
    actions = rgetattr(object_class, 'Meta.actions', [])

    for object_action, description in actions:
        if object_action == action:
            return description

    return None


def get_inherited_actions(action, tablename):
    object_class = get_class_by_tablename(tablename)
    inherited_actions = rgetattr(object_class, 'Meta.inherited_actions', [])

    for object_action, mapping in inherited_actions:
        if object_action == action:
            return mapping

    return []
