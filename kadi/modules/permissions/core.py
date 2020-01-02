from functools import wraps

from flask import abort
from flask_login import current_user

from .models import Permission, Role
from kadi.lib.db import get_class_by_tablename
from kadi.lib.cache import memoize_request
from kadi.lib.flask import get_proxied_object
from kadi.lib.utils import rgetattr
from kadi.modules.accounts.models import User
from kadi.modules.groups.models import Group

@memoize_request
def _get_permissions(subject, action, tablename, check_groups=True):
    subject = get_proxied_object(subject)

    group_permissions_query = None
    if isinstance(subject, User) and check_groups:
        from kadi.modules.groups.core import get_user_groups
        group_ids = get_user_groups(subject).with_entities(Group.id)

        # Fine-grained permissions.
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

    # Fine-grained permissions.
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


@memoize_request
def has_permission(subject, action, tablename, object_id, check_groups=True,
                   permit_self=True):
    """Check if a user or group has permission to perform a specific action.

    Includes all fine-grained permissions as well as all permissions from the
    roles of the user or group.

    :param subject: The user or group object.
    :param action: The action to check for.
    :param tablename: The table name of the object to check.
    :param object_id: The ID of a specific object or ``None`` for a global
        permission.
    :param check_groups: (optional) Flag indicating if the group's of a user
        should be checked as well for their permissions.
    :param permit_self: (optional) Flag indicating if a user should be
        permitted to perform actions related to themselves no matter what.
    :return: ``True`` if permission is granted, ``False`` otherwise or if the
        object instance to check does not exist.
    """

    # Check if the object class exists.
    object_class = get_class_by_tablename(tablename)
    if not object_class:
        return False

    permissions = _get_permissions(
        subject,
        action,
        tablename,
        check_groups=check_groups,
    )

    # Check global actions.
    if permissions.filter_by(object_id=None).first() is not None:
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
        'Meta.permissions',
        {},
    ).get('default_permissions', {})

    if action in default_permissions:
        for attr, val in default_permissions[action].items():
            if getattr(object_instance, attr, None) == val:
                return True

    # Finally check regular permissions.
    return permissions.filter_by(object_id=object_id).first() is not None


@memoize_request
def get_permitted_objects(subject, action, tablename, check_groups=True):
    """Get all objects a user or group has a specific permission for.

    Includes all fine-grained permissions as well as all permissions from the
    roles of the user or group.

    :param subject: The user or group object.
    :param action: The action to check for.
    :param tablename: The table name of the object to check.
    :param check_groups: (optional) Flag indicating if the group's of a user
        should be checked as well for their permissions.
    :return: The permitted objects as query object.
    """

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

    # Check global actions.
    if permissions.filter_by(object_id=None).first():
        return object_class.query

    # Get objects with fitting default permissions.
    default_permissions = rgetattr(
        object_class,
        'Meta.permissions',
        {},
    ).get('default_permissions', {})

    default_objects_query = None
    if action in default_permissions:
        attrs = []
        for attr, val in default_permissions[action].items():
            attrs.append(getattr(object_class, attr, None) == val)
        if attrs:
            default_objects_query = object_class.query.filter(*attrs)

    # Get objects for regular permissions.
    object_ids = permissions.with_entities(Permission.object_id)
    objects_query = object_class.query.filter(object_class.id.in_(object_ids))

    if default_objects_query:
        objects_query = objects_query.union(default_objects_query)

    return objects_query


def permission_required(action, tablename, object_id_identifier,
                        status_code=403):
    """Decorator to add acces restrictions to a view function.

    Uses :func:`has_permission` to check for access permission. If a user is
    not authenticated in the first place or if the object instance to check
    does not exist, the request will automatically get aborted with a 404
    status code.

    :param action: The action to check for.
    :param tablename: The table name of the object to check.
    :param object_id_identifier: The name of the object_id variable to use,
        which needs to be part of the keyword arguments of the decorated
        function.
    :param status_code: (optional) The status code to use if no permission was
        granted.
    """
    def decorator(func):
        @wraps(func)
        def decorated_view(*args, **kwargs):
            # Always return 404 to anonymous users.
            if not current_user.is_authenticated:
                abort(404)

            if object_id_identifier:
                object_id = kwargs[object_id_identifier]
            else:
                object_id = None

            object_class = get_class_by_tablename(tablename)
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
