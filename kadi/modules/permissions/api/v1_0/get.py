from functools import partial

from flask_login import login_required

from kadi.lib.api.blueprint import api
from kadi.lib.api.utils import json_response
from kadi.lib.flask import url_for


api = partial(api.route, methods=['GET'])


@api('/permissions')
@login_required
def get_permissions():
    """Get all permission endpoints.

    :status 200: Return the endpoints.
    """
    endpoints = {
        'roles': url_for('api.get_roles'),
    }

    return json_response(200, endpoints)


@api('/permissions/roles')
@login_required
def get_roles():
    """Get all role endpoints.

    :status 200: Return the endpoints.
    """
    endpoints = {
        'records': url_for('api.get_record_roles'),
        'collections': url_for('api.get_collection_roles'),
        'groups': url_for('api.get_group_roles'),
    }

    return json_response(200, endpoints)


