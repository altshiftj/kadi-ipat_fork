from flask import g, request, url_for as _url_for
from werkzeug import LocalProxy

def request_wants_type(type):
    best = request.accept_mimetypes.best_match([type, 'text/html'])
    return (best == type and request.accept_mimetypes[best]
            > request.accept_mimetypes['text/html'])

def _copy_params_values(value):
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
            new_params[param] = _copy_params_values(values)

    return new_params

def include_url_params(params, **kwargs):
    new_params = {}
    for param, values in params.items():
        new_params[param] = _copy_params_values(values)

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
        new_params[param] = _copy_params_values(values)

    for param, values in kwargs.items():
        new_params[param] = values

    return new_params

def modify_url_params(params, include={}, exclude={}, toggle={}, replace={}):
    new_params = include_url_params(params, **include)
    new_params = exclude_url_params(new_params, **exclude)
    new_params = toggle_url_params(new_params, **toggle)
    new_params = replace_url_params(new_params, **replace)
    return new_params

def get_proxied_object(obj):
    """Return the actual object a context local currently points to."""
    if isinstance(obj, LocalProxy):
        return obj._get_current_object()
    return obj

# The options contain the type to convert to as well as a default value.
def request_args_to_dict(args, options):
    args_dict = {}
    for key, (arg_type, default) in options.items():
        if isinstance(arg_type, list):
            arg_type = arg_type[0]
            args_dict[key] = args.getlist(key, type=arg_type)

            if not args_dict[key]:
                args_dict[key] = default
        else:
            args_dict[key] = args.get(key, default, type=arg_type)
    return args_dict

def url_for(endpoint, **kwargs):
    if endpoint.startswith('api.'):
        api_version = getattr(g, 'api_version', None)

        if api_version is not None:
            endpoint = '{}_v{}'.format(endpoint, api_version.replace('.', '_'))

        if not kwargs.get('_external', False):
            kwargs['_external'] = True

    return _url_for(endpoint, **kwargs)
