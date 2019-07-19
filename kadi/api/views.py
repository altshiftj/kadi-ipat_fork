import re

from flask import g, request
from flask_login import login_required

from .blueprint import api
from kadi.api.util import json_response
from kadi.lib.flask import url_for

@api.before_app_request
def before_app_request():
    g.is_api_call = False

    path = request.path
    if path.startswith('/api'):
        g.is_api_call = True
        g.internal_api_call = False
        g.api_version = None

        parts = path[1:].split('/')
        if len(parts) > 1 and re.match('^v[0-9]+.[0-9]+$', parts[1]):
            g.api_version = parts[1][1:]

        g.internal_api_call = False
        if request.args.get('_internal') is not None:
            g.internal_api_call = True

@api.route('')
@login_required
def api():
    endpoints = {
        'collections': url_for('api.get_collections'),
        'groups': url_for('api.get_groups'),
        'notifications': url_for('api.get_notifications'),
        'permissions': url_for('api.permissions'),
        'records': url_for('api.get_records'),
        'users': url_for('api.get_users'),
    }
    return json_response(200, endpoints)
