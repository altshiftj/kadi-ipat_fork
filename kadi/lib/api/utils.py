from flask import current_app, json

from kadi.lib.flask import url_for
from kadi.lib.utils import create_pagination


def json_response(status_code, body=None, headers=None):
    body = body if body is not None else {}
    headers = headers if headers is not None else {}

    response = current_app.response_class(
        response=json.dumps(body),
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
