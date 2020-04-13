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


import math
import operator
import random
import string
from collections import namedtuple
from datetime import datetime, timezone
from importlib import import_module

from werkzeug.local import LocalProxy


class SimpleReprMixin:
    """Mixin to add a simple implementation of ``__repr__`` to a class.

    The provided implementation uses all instance or class attributes specified
    in the ``Meta.representation`` attribute of the inheriting class. It should
    be a list of strings specifying the attributes to use in the
    representation.

    **Example:**

    .. code-block:: python3

        class Foo:
            class Meta:
                representation = ['bar', 'baz']

            bar = 1
            baz = 2

    .. code-block:: python3

        >>> repr(Foo())
        'Foo(bar=1, baz=2)'
    """

    def __repr__(self):
        return '{}({})'.format(
            self.__class__.__name__,
            ', '.join('{}={!r}'.format(
                attr,
                getattr(self, attr),
            ) for attr in self.Meta.representation),
        )


def named_tuple(tuple_name, **kwargs):
    r"""Convenience function to build a 'namedtuple' from keyword arguments.

    :param tuple_name: The name of the tuple.
    :param \**kwargs: The keys and values of the tuple.
    :return: The 'namedtuple' instance.
    """
    NamedTuple = namedtuple(tuple_name, list(kwargs.keys()))
    return NamedTuple(*list(kwargs.values()))


def find_dict_in_list(dict_list, key, value):
    """Find a dictionary with a specific key and value in a list.

    :param dict_list: A list of dictionaries to search.
    :param key: The key to search for.
    :param value: The value to search for.
    :return: The dictionary or ``None`` if it was not found.
    """
    for item in dict_list:
        if item.get(key) == value:
            return item

    return None


def get_truth(left, op, right):
    """Compare two values with a given operator.

    :param left: The left value.
    :param op: One of ``'=='``, ``'!='``, ``'>'``, ``'<'``, ``'>='`` or
        ``'<='``.
    :param right: The right value.
    :return: The boolean result of the comparison.
    """
    ops = {
        '==': operator.eq,
        '!=': operator.ne,
        '>': operator.gt,
        '<': operator.lt,
        '>=': operator.ge,
        '<=': operator.le,
    }
    return ops[op](left, right)


def create_pagination(total, page, per_page, num_pages=10):
    """Create pagination information given a total amount of items.

    :param total: The total amount of items.
    :param page: The current page.
    :param per_page: Items per page.
    :param num_pages: (optional) Maximum number of pages in the pagination.
    :return: Pagination object with the following attributes:

        - **pages**: List of pages (integers) in the pagination.
        - **total_pages**: Total amount of pages.
        - **has_next**: Flag indicating wether there is another page after the
          current one.
        - **has_prev**: Flag indicating wether there is another page before the
          current one.
    """
    has_next = total > page * per_page
    has_prev = page > 1
    total_pages = math.ceil(total / per_page)

    pages = []
    for i in range(max(page - num_pages // 2, 1), total_pages + 1):
        pages.append(i)
        if len(pages) == num_pages:
            break

    return named_tuple(
        'Pagination',
        pages=pages,
        total_pages=total_pages,
        has_next=has_next,
        has_prev=has_prev,
    )


def rgetattr(obj, name, default=None):
    """Get a nested attribute of an object.

    :param obj: The object to get the attribute from.
    :param name: The name of the attribute in the form of ``'foo.bar.baz'``.
    :param default: (optional) The default value to return if the attribute
        could not be found.
    :return: The attribute or the default value if it could not be found.
    """
    attr = obj
    for _name in name.split('.'):
        try:
            attr = getattr(attr, _name)
        except AttributeError:
            return default

    return attr


def get_class_by_name(name):
    """Get a class given its name.

    :param name: The complete name of the class in the form of
        ``'foo.bar.Baz'``.
    :return: The class or ``None`` if it could not be found.
    """
    names = name.rsplit('.', 1)
    if len(names) <= 1:
        return None

    try:
        mod = import_module(names[0])
    except ImportError:
        return None

    return getattr(mod, names[1], None)


def is_special_float(value):
    """Check if a float value is a special value, i.e. ``nan`` or ``inf``.

    :param value: The float value to check.
    :return: ``True`` if the value is a special float value, ``False``
        otherwise.
    """
    return math.isnan(value) or math.isinf(value)


def flatten_list(value):
    """Flatten a list of lists.

    :param value: The list to flatten.
    :return: A flattened copy of the list.
    """
    result = []

    for item in value:
        if isinstance(item, list):
            result += flatten_list(item)
        else:
            result.append(item)

    return result


def is_iterable(value, include_string=False):
    """Check if a value is an iterable.

    :param value: The value to check.
    :param include_string: (optional) Flag indicating wether a string value
        should be treated as a valid iterable or not.
    :return: ``True`` if the value is iterable, ``False`` otherwise.
    """
    if not include_string and isinstance(value, str):
        return False

    try:
        iter(value)
        return True
    except TypeError:
        return False


def utcnow():
    """Create a timezone aware datetime object of the current time in UTC.

    :return: A datetime object as specified in Python's ``datetime`` module.
    """
    return datetime.now(timezone.utc)


def random_alnum(length=16):
    """Generate a random alphanumeric string with a given length.

    :param length: (optional) The length of the string.
    :return: The generated string.
    """
    choices = random.choices(string.ascii_letters + string.digits, k=length)
    return ''.join(choices)


def get_proxied_object(obj):
    """Return the actual object a Flask/Werkzeug ``LocalProxy`` currently
    points to.

    :param obj: The proxy object.
    :return: The actual, proxied object.
    """
    if isinstance(obj, LocalProxy):
        return obj._get_current_object()

    return obj
