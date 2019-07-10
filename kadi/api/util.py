from kadi.lib.flask import url_for
from kadi.lib.util import create_pagination

def create_pagination_data(total_items, page, per_page, endpoint, **kwargs):
    pagination = create_pagination(total_items, page, per_page)

    url_args = {
        'endpoint': endpoint,
        'per_page': per_page,
        '_external': True,
        **kwargs,
    }

    data = {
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
        data['_pagination']['_links']['prev'] = \
            url_for(page=page - 1, **url_args)
    if pagination.has_next:
        data['_pagination']['_links']['next'] = \
            url_for(page=page + 1, **url_args)

    return data
