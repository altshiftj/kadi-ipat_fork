import re

from flask import g, request
from flask_login import login_required

from .blueprint import api
from kadi.api.utils import json_response
from kadi.lib.db.tags import Tag
from kadi.lib.flask import url_for

@api.before_app_request
def before_app_request():
    g.internal_api_call = False
    g.api_version = None

    if request.path.startswith('/api'):
        if request.args.get('_internal') is not None:
            g.internal_api_call = True

        parts = request.path[1:].split('/')
        if len(parts) > 1 and re.match('^v[0-9]+.[0-9]+$', parts[1]):
            g.api_version = parts[1][1:]

@api.route('')
@login_required
def get_endpoints():
    endpoints = {
        'collections': url_for('api.get_collections'),
        'groups': url_for('api.get_groups'),
        'notifications': url_for('api.get_notifications'),
        'permissions': url_for('api.permissions'),
        'records': url_for('api.get_records'),
        'users': url_for('api.get_users'),
    }
    return json_response(200, endpoints)

@api.route('/tags')
@login_required
def select_tags():
    page = request.args.get('page', 1, type=int)
    term = request.args.get('term', '')

    tags = Tag.query \
        .filter(Tag.name.ilike('%{}%'.format(term))) \
        .order_by(Tag.name) \
        .paginate(page, 10, False)

    data = {'results': []}
    for tag in tags.items:
        data['results'].append({
            'id': tag.name,
            'text': tag.name,
        })

    data['pagination'] = {
        'more': tags.has_next,
    }

    return json_response(200, data)
