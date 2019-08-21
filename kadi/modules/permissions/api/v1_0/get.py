from functools import partial

from flask_login import login_required

from kadi.api.blueprint import api
from kadi.api.utils import json_response
from kadi.ext.db import db
from kadi.lib.db.utils import get_class_of_relationship
from kadi.lib.flask import url_for
from kadi.lib.utils import rgetattr
from kadi.modules.permissions.permissions import get_action_description

api = partial(api.route, methods=['GET'])

@api('/permissions')
@login_required
def permissions():
    endpoints = {
        'permission_inheritance': url_for('api.get_inherited_actions'),
        'roles': url_for('api.roles'),
    }
    return json_response(200, endpoints)

@api('/permissions/roles')
@login_required
def roles():
    endpoints = {
        'records': url_for('api.get_record_roles'),
        'collections': url_for('api.get_collection_roles'),
        'groups': url_for('api.get_group_roles'),
    }
    return json_response(200, endpoints)

@api('/permissions/permission_inheritance')
@login_required
def get_inherited_actions():
    items = []
    for model in db.Model._decl_class_registry.values():
        inherited_actions = rgetattr(model, 'Meta.inherited_actions', None)
        if inherited_actions is None:
            continue

        items.append({
            'object': model.__tablename__,
            'permissions': [{
                'action': {
                    'name': action,
                    'description': get_action_description(
                        action,
                        model.__tablename__,
                    ),
                },
                'mapping': [{
                    'action': inherited_action,
                    'object': get_class_of_relationship(
                        model,
                        relationship,
                    ).__tablename__,
                } for relationship, inherited_action in mapping],
            } for action, mapping in inherited_actions]
        })

    return json_response(200, items)
