import math
import operator
from collections import namedtuple
from datetime import datetime
from importlib import import_module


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
        attrs = rgetattr(self, 'Meta.representation', [])
        return '{}({})'.format(
            self.__class__.__name__,
            ', '.join('{}={!r}'.format(
                attr,
                getattr(self, attr),
            ) for attr in attrs),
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
        - **has_next**: Flag indicating if there is another page after the
          current one.
        - **has_prev**: Flag indicating if there is another page before the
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


def pretty_type_name(cls_or_string):
    """Return a prettier type name based on a builtin type or a string.

    :param cls_or_string: A class reference of some builtin type (e.g. ``str``)
        or a corresponding string (e.g. ``'str'``).
    :return: The pretty type name.
    """
    type_str = cls_or_string
    if not isinstance(type_str, str):
        type_str = type_str.__name__

    if type_str == 'str':
        return 'string'
    elif type_str == 'int':
        return 'integer'
    elif type_str == 'bool':
        return 'boolean'
    elif type_str == 'dict':
        return 'dictionary'

    return type_str


def timestamp(date_time=None):
    """Build a timestamp from a specific date and time.

    The timestamp will be in the form of '%Y%m%d%H%M%S%f' with the last
    three numbers (i.e. the microseconds) cut off.

    :param date_time: (optional) A datetime object as specified in Python's
        ``datetime`` module. Defaults to the current time in UTC.
    :return: The timestamp as string.
    """
    if date_time is None:
        date_time = datetime.utcnow()
    return date_time.strftime('%Y%m%d%H%M%S%f')[:-3]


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
