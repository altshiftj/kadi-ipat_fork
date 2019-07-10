from kadi.ext.db import db
from kadi.lib.db import get_class_by_tablename
from kadi.lib.util import rgetattr
from kadi.modules.permissions.models import Permission, Role

def _setup_global_permissions(object):
    model = get_class_by_tablename(object)
    for action, _ in rgetattr(model, 'Meta.global_actions', {}):
        permission = Permission.query.filter_by(
            action=action,
            object=object,
            object_id=None,
        ).first()
        if not permission:
            permission = Permission(action=action, object=object)
            db.session.add(permission)
            print('{} added'.format(permission))
        else:
            print('{} already exists'.format(permission))

def setup_permissions():
    _setup_global_permissions('group')
    _setup_global_permissions('user')
    _setup_global_permissions('collection')
    _setup_global_permissions('record')
    db.session.commit()

def _setup_global_roles(name, objects):
    role = Role.query.filter_by(name=name, object=None, object_id=None).first()
    if not role:
        role = Role(name=name)
        db.session.add(role)
        print('{} added'.format(role))
    else:
        print('{} already exists'.format(role))
    for object, actions in objects.items():
        for action in actions:
            permission = Permission.query.filter_by(
                action=action,
                object=object,
                object_id=None,
            ).first()
            if not permission:
                print('Permission({}, {}) not found '.format(action, object))
                continue
            if permission in role.permissions:
                print('{} already contains {}'.format(role, permission))
                continue
            role.permissions.append(permission)
            print('{} added to {}'.format(permission, role))

def setup_system_roles():
    _setup_global_roles('admin', {
        'group': [
            'create',
            'read',
            'update',
            'delete',
            'members',
            'link',
        ],
        'user': [
            'read',
        ],
        'collection': [
            'create',
            'read',
            'update',
            'delete',
            'permissions',
            'link',
        ],
        'record': [
            'create',
            'read',
            'update',
            'delete',
            'permissions',
            'link',
        ],

    })
    _setup_global_roles('member', {
        'group': [
            'create',
        ],
        'user': [
            'read',
        ],
        'collection': [
            'create',
        ],
        'record': [
            'create',
        ],
    })
    _setup_global_roles('guest', {})
    db.session.commit()
