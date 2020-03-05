# Copyright 2020 Karlsruhe Institute of Technology
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.


import re
from functools import wraps

from flask import abort, current_app, g, json, request

from kadi.ext.db import db
from kadi.lib.db import get_class_by_tablename
from kadi.lib.utils import create_pagination, rgetattr

from .models import AccessToken, AccessTokenScope


def is_api_request():
    """Check if the current request is an API request.

    A request is an API request if the path of the current request path starts
    with ``'/api'``.

    :return: ``True`` if the request is an API request, ``False`` otherwise.
    """
    return re.match('^\\/api($|\\/.*)$', request.path)


def is_internal_api_request():
    """Check if the current API request is an 'internal' one.

    An API request is marked as internal if it includes a query parameter
    ``_internal`` with any value (e.g. ``'https://...?_internal=true'``). Note
    that this does not mean that the request is actually internal, i.e. it is
    still not safe to include any sensitive information in a response.

    :return: ``True`` if the request is internal, ``False`` otherwise.
    """
    return is_api_request() and request.args.get('_internal') is not None


def get_api_version():
    """Get the API version from the current request.

    The API version will be parsed from the current request path.

    :return: The current API version or ``None`` if the current request is not
        an API request or no valid version is found.
    """
    if is_api_request():
        api_versions = current_app.config['API_VERSIONS']

        parts = request.path[1:].split('/')
        if len(parts) > 1 and re.match('^v[0-9]+.[0-9]+$', parts[1]):
            api_version = parts[1][1:]

            if api_version in api_versions:
                return api_version

    return None


def get_api_access_token():
    """Get a personal API access token from the current request.

    The API version will be parsed from the current request path.

    :return: The current personal access token object or ``None`` if the
        current request is not an API request or no valid token is found.
    """
    if is_api_request():
        auth_header = request.headers.get('Authorization')
        if not auth_header:
            return None

        parts = auth_header.split(None, 1)
        if len(parts) == 2 and parts[0] == 'Bearer':
            return AccessToken.filter_by_token(parts[1])

    return None


def json_response(status_code, body=None, headers=None):
    """Return a JSON response to a client.

    :param status_code: The status code of the response.
    :param body: (optional) The request body as dictionary.
    :param headers: (optional) A dictionary of additional response headers.
    :return: The JSON response.
    """
    body = body if body is not None else {}
    headers = headers if headers is not None else {}

    response = current_app.response_class(
        response=json.dumps(body, ensure_ascii=False),
        status=status_code,
        mimetype='application/json',
    )

    for key, value in headers.items():
        response.headers[key] = value

    return response


def create_pagination_data(total, page, per_page, endpoint, **kwargs):
    r"""Create pagination information for use in a JSON response.

    Since the pagination data will include links to the current, next and
    previous 'pages', the necessary information to build said links needs to be
    given as well, i.e. the endpoint and its corresponding URL parameters.

    :param total: The total amount of items.
    :param page: The current page.
    :param per_page: Items per page.
    :param endpoint: The endpoint of the current request to build links to the
        current, next and previous page.
    :param \**kwargs: (optional) Additional keyword arguments to build the
        links with.
    :return: The pagination information as dictionary in the following form:

        .. code-block:: python3

            {
                'items': [],
                '_pagination': {
                    'page': 2,
                    'per_page': 10,
                    'total_pages': 3,
                    'total_items': 25,
                    '_links': {
                        'prev': 'https://...?page=1&...',
                        'self': 'https://...?page=2&...',
                        'next': 'https://...?page=3&...',
                    },
                },
            }

        The list of items is initially empty and can be filled afterwards with
        whatever data should be returned. Note that the links to the previous
        and next pages are only present if the respective page actually exists.

    """
    from kadi.lib.flask import url_for

    pagination = create_pagination(total, page, per_page)

    url_args = {
        'endpoint': endpoint,
        'per_page': per_page,
        **kwargs,
    }

    data = {
        'items': [],
        '_pagination': {
            'page': page,
            'per_page': per_page,
            'total_pages': pagination.total_pages,
            'total_items': total,
            '_links': {
                'self': url_for(page=page, **url_args),
            },
        },
    }

    if pagination.has_prev:
        data['_pagination']['_links']['prev'] = url_for(
            page=page - 1,
            **url_args,
        )
    if pagination.has_next:
        data['_pagination']['_links']['next'] = url_for(
            page=page + 1,
            **url_args,
        )

    return data


def get_access_token_scopes():
    """Get all possible access token scopes.

    See :class:`.AccessTokenScope`.

    :return: A dictionary mapping a scope's object to its respective actions.
    """
    api_scopes = {}

    for tablename in db.metadata.tables.keys():
        model = get_class_by_tablename(tablename)

        actions = rgetattr(model, 'Meta.permissions', {}).get('actions', [])
        global_actions = rgetattr(model, 'Meta.permissions', {}) \
            .get('global_actions', [])

        permission_scopes = []
        for action, _ in actions + global_actions:
            if action not in permission_scopes:
                permission_scopes.append(action)

        if permission_scopes:
            api_scopes[tablename] = permission_scopes

    api_scopes.update(current_app.config['API_SCOPES'])
    return api_scopes


def scopes_required(*scopes, operator='AND'):
    r"""Decorator to add required access token scopes to an API endpoint.

    **Example:**

    .. code-block:: python3

        @route('/records')
        @scopes_required('record.read')
        def get_records():
            pass

    :param \*scopes: One or multiple scopes in the form of
        ``'<object>.<action>'``. See :class:`.AccessTokenScope`. If no scopes
        are given, access through a token is not allowed.
    :param operator: (optional) The operator the given scopes should be
        combined with. One of ``'AND'`` or ``'OR'``.
    """
    def decorator(func):
        # Store all scopes in the function object so they can easily be
        # accessed again when generating the documentation.
        func._scope = {
            'scopes': scopes,
            'operator': operator
        }

        @wraps(func)
        def decorated_view(*args, **kwargs):
            from kadi.modules.errors.utils import json_error_response

            current_token = getattr(g, 'access_token', None)
            if current_token is not None:
                # No access through token allowed.
                if len(scopes) == 0:
                    abort(404)

                # No scopes means full access.
                if current_token.scopes.count() > 0:
                    current_token_scopes = current_token.scopes.with_entities(
                        AccessTokenScope.object,
                        AccessTokenScope.action,
                    ).all()

                    required_scopes = []
                    for scope in scopes:
                        required_scopes.append(tuple(scope.split('.', 1)))

                    valid_scopes = [scope in current_token_scopes
                                    for scope in required_scopes]

                    if (operator not in ['AND', 'OR']
                            or (operator == 'AND' and not all(valid_scopes))
                            or (operator == 'OR' and not any(valid_scopes))):
                        abort(json_error_response(
                            401,
                            description='Access token has insufficient scope.',
                        ))

            return func(*args, **kwargs)

        return decorated_view
    return decorator
