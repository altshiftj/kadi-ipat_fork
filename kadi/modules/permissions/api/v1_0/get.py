from functools import partial

from flask_login import login_required

from kadi.ext.db import db
from kadi.lib.api.blueprint import api
from kadi.lib.api.utils import json_response
from kadi.lib.flask import url_for
from kadi.modules.permissions.utils import get_permission_scopes


api = partial(api.route, methods=['GET'])


@api('/permissions')
@login_required
def get_permissions():
    endpoints = {
        'roles': url_for('api.get_roles'),
        'scopes': url_for('api.get_scopes'),
    }
    return json_response(200, endpoints)


@api('/permissions/roles')
@login_required
def get_roles():
    endpoints = {
        'records': url_for('api.get_record_roles'),
        'collections': url_for('api.get_collection_roles'),
        'groups': url_for('api.get_group_roles'),
    }
    return json_response(200, endpoints)


@api('/permissions/scopes')
@login_required
def get_scopes():
    scopes = {}
    for tablename in db.metadata.tables.keys():
        permission_scopes = get_permission_scopes(tablename)

        if permission_scopes:
            scopes[tablename] = permission_scopes

    return json_response(200, scopes)
