from io import BytesIO

from flask import current_app, g, request, url_for as _url_for
from werkzeug.local import LocalProxy
from werkzeug.wsgi import FileWrapper

from kadi.ext.static_digest import static_digest


def request_wants_type(type):
    best = request.accept_mimetypes.best_match([type, 'text/html'])
    return (best == type and request.accept_mimetypes[best]
            > request.accept_mimetypes['text/html'])


def get_proxied_object(obj):
    """Return the actual object a context local currently points to."""
    if isinstance(obj, LocalProxy):
        return obj._get_current_object()
    return obj


def paginated_request_data(per_page=10):
    page = request.args.get('page', 1, type=int)
    _per_page = request.args.get('per_page', per_page, type=int)
    per_page = per_page if _per_page < 0 else _per_page
    return page, per_page


def url_for(endpoint, **kwargs):
    """Generate an URL based on a given endpoint.

    Wraps Flask's 'url_for' function with additional support for API
    versioning. If the endpoint is an API endpoint (starting with 'api.'') and
    the current request includes an API version, then this version will also be
    included in the resulting URL again.
    """
    if endpoint.startswith('api.'):
        kwargs['_external'] = True

        api_version = getattr(g, 'api_version', None)
        if api_version is not None:
            endpoint = '{}_v{}'.format(endpoint, api_version.replace('.', '_'))

    return _url_for(endpoint, **kwargs)


def static_url(filename):
    return static_digest.static_url_for('static', filename=filename)


def _copy_param_values(value):
    if isinstance(value, list):
        # Creates a shallow copy of the list.
        return value[:]
    else:
        return value


def has_url_param(params, param=None, value=None):
    values = params.get(param)
    if values:
        if value:
            if isinstance(values, list):
                return value in values
            return value == values
        return True
    return False


def exclude_url_params(params, **kwargs):
    new_params = {}
    for param, values in params.items():
        if param in kwargs:
            excluded = kwargs[param]
            # None excludes all parameter values.
            if excluded is None:
                continue

            if not isinstance(excluded, list):
                excluded = [excluded]

            if not isinstance(values, list):
                values = [values]

            new_values = []
            for value in values:
                if value not in excluded:
                    new_values.append(value)
            if new_values:
                new_params[param] = new_values
        else:
            new_params[param] = _copy_param_values(values)

    return new_params


def include_url_params(params, **kwargs):
    new_params = {}
    for param, values in params.items():
        new_params[param] = _copy_param_values(values)

    for param, values in kwargs.items():
        if param in params:
            if not isinstance(new_params[param], list):
                new_params[param] = [new_params[param]]

            if not isinstance(values, list):
                values = [values]

            for value in values:
                new_params[param].append(value)
        else:
            new_params[param] = values

    return new_params


def toggle_url_params(params, **kwargs):
    new_params = params
    for param, values in kwargs.items():
        if isinstance(values, list):
            for value in values:
                if has_url_param(params, param=param, value=value):
                    new_params = exclude_url_params(
                        new_params,
                        **{param: value},
                    )
                else:
                    new_params = include_url_params(
                        new_params,
                        **{param: value},
                    )
        else:
            if has_url_param(params, param=param, value=values):
                new_params = exclude_url_params(new_params, **{param: values})
            else:
                new_params = include_url_params(new_params, **{param: values})

    return new_params


def replace_url_params(params, **kwargs):
    new_params = {}
    for param, values in params.items():
        new_params[param] = _copy_param_values(values)

    for param, values in kwargs.items():
        new_params[param] = values

    return new_params


def modify_url_params(params, include=None, exclude=None, toggle=None,
                      replace=None):
    new_params = params

    if include is not None:
        new_params = include_url_params(params, **include)
    if exclude is not None:
        new_params = exclude_url_params(new_params, **exclude)
    if toggle is not None:
        new_params = toggle_url_params(new_params, **toggle)
    if replace is not None:
        new_params = replace_url_params(new_params, **replace)

    return new_params


def download_string(data, filename, mimetype='text/plain'):
    mem = BytesIO()
    mem.write(data.encode())
    mem.seek(0)

    # https://github.com/unbit/uwsgi/issues/1126
    file_wrapper = FileWrapper(mem)
    headers = {
        'Content-Disposition': 'attachment; filename="{}"'.format(filename)
    }

    response = current_app.response_class(
        file_wrapper,
        mimetype=mimetype,
        headers=headers,
        direct_passthrough=True,
    )

    return response
