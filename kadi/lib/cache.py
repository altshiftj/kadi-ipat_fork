from functools import wraps
from inspect import getcallargs

from flask import current_app, g, has_request_context


def _make_hashable(obj):
    if isinstance(obj, (list, set)):
        return tuple([_make_hashable(item) for item in obj])
    elif isinstance(obj, dict):
        return frozenset((k, _make_hashable(v)) for k, v in obj.items())
    return obj


# The memoize_request function is based on Indicos's memoize_request function
# which is available on the following URL:
# https://github.com/indico/indico/blob/master/indico/util/caching.py
#
# Indico is licensed under the MIT license.
# ======================================================================
# Copyright (c) European Organization for Nuclear Research (CERN)
#
# Permission is hereby granted, free of charge, to any person obtaining a copy
# of this software and associated documentation files (the "Software"), to deal
# in the Software without restriction, including without limitation the rights
# to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
# copies of the Software, and to permit persons to whom the Software is
# furnished to do so, subject to the following conditions:
#
# The above copyright notice and this permission notice shall be included in
# all copies or substantial portions of the Software.
#
# THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
# IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
# FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
# AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
# LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
# OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
# SOFTWARE.
# =====================================================================
def memoize_request(func):
    """Cache a function call's result during a request."""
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
