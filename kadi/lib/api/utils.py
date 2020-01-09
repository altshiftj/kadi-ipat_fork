from functools import wraps

from flask import abort, current_app, g, json

from .models import AccessTokenScope
from kadi.lib.flask import url_for
from kadi.lib.utils import create_pagination


def is_internal_api_call():
    return getattr(g, 'internal_api_call', False)


def json_response(status_code, body=None, headers=None):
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


def create_pagination_data(total_items, page, per_page, endpoint, **kwargs):
    pagination = create_pagination(total_items, page, per_page)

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
            'total_items': total_items,
            '_links': {
                'self': url_for(page=page, **url_args),
            }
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


def scopes_required(*scopes, operator='AND'):
    """Add required access token scopes to an API endpoint."""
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
                    abort(json_error_response(404))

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
