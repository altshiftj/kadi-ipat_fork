from flask import current_app

from kadi.ext.db import db
from kadi.lib.db.utils import get_class_by_tablename
from kadi.lib.utils import rgetattr
from kadi.modules.permissions.models import Permission, Role

def _setup_global_permissions(obj):
    model = get_class_by_tablename(obj)

    for action, _ in rgetattr(model, 'Meta.global_actions', {}):
        permission = Permission.query.filter_by(
            action=action,
            object=obj,
            object_id=None,
        ).first()

        if not permission:
            permission = Permission.create(action=action, object=obj)
            print('{} added'.format(permission))
        else:
            print('{} already exists'.format(permission))

def setup_global_permissions():
    _setup_global_permissions('group')
    _setup_global_permissions('user')
    _setup_global_permissions('collection')
    _setup_global_permissions('record')
    db.session.commit()

def _setup_system_roles(name, objects):
    role = Role.query.filter_by(name=name, object=None, object_id=None).first()

    if not role:
        role = Role.create(name=name)
        print('{} added'.format(role))
    else:
        print('{} already exists'.format(role))

    for obj, actions in objects.items():
        for action in actions:
            permission = Permission.query.filter_by(
                action=action,
                object=obj,
                object_id=None,
            ).first()

            if not permission:
                print('Permission({}, {}) not found '.format(action, obj))
                continue

            if permission in role.permissions:
                print('{} already contains {}'.format(role, permission))
                continue

            role.permissions.append(permission)
            print('{} added to {}'.format(permission, role))

def setup_system_roles():
    system_role = current_app.config['SYSTEM_ROLES']

    for name, objects in system_role.items():
        _setup_system_roles(name, objects)

    db.session.commit()
