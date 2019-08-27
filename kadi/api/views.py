import re

from flask import g, request

from .blueprint import api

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
