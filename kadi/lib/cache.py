from functools import wraps
from inspect import getcallargs

from flask import current_app, g, has_request_context


def _make_hashable(obj):
    if isinstance(obj, (list, set)):
        return tuple([_make_hashable(item) for item in obj])
    elif isinstance(obj, dict):
        return frozenset((k, _make_hashable(v)) for k, v in obj.items())
    return obj


def memoize_request(func):
    """Decorator to cache a function call's result during a request.

    Uses an in-memory dictionary as cache. The functions fully qualified name
    and arguments will be used as key to store it's result for following calls.
    """
    @wraps(func)
    def decorated_function(*args, **kwargs):
        if not has_request_context() or current_app.testing:
            return func(*args, **kwargs)

        try:
            cache = g.memoize_cache
        except AttributeError:
            g.memoize_cache = cache = {}

        key = (
            func.__module__,
            func.__name__,
            _make_hashable(getcallargs(func, *args, **kwargs)),
        )

        if key not in cache:
            cache[key] = func(*args, **kwargs)
        return cache[key]

    return decorated_function
