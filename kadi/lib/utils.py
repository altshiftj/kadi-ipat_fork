import math
import operator
from collections import namedtuple
from datetime import datetime
from importlib import import_module


class SimpleReprMixin:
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
    NamedTuple = namedtuple(tuple_name, list(kwargs.keys()))
    return NamedTuple(*list(kwargs.values()))


def find_dict_in_list(list, attr, val):
    for item in list:
        if item.get(attr) == val:
            return item
    return None


def get_truth(a, op, b):
    ops = {
        '==': operator.eq,
        '!=': operator.ne,
        '>': operator.gt,
        '<': operator.lt,
        '>=': operator.ge,
        '<=': operator.le,
    }
    return ops[op](a, b)


def create_pagination(total, page, per_page, num_pages=10):
    """Create a manual pagination."""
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
    """Get a nested attribute of an object."""
    attr = obj
    for _name in name.split('.'):
        try:
            attr = getattr(attr, _name)
        except AttributeError:
            return default
    return attr


def import_class(string):
    """Import a class given its complete import name."""
    names = string.rsplit('.', 1)
    if len(names) <= 1:
        return None

    try:
        mod = import_module(names[0])
    except ImportError:
        return None

    return getattr(mod, names[1], None)


def pretty_type_name(cls_or_string):
    type_str = cls_or_string
    if not isinstance(type_str, str):
        type_str = type_str.__name__

    if type_str == 'str':
        return 'string'
    elif type_str == 'int':
        return 'integer'
    elif type_str == 'float':
        return 'float'
    elif type_str == 'bool':
        return 'boolean'
    elif type_str == 'dict':
        return 'dictionary'
    elif type_str == 'list':
        return 'list'
    elif type_str == 'tuple':
        return 'tuple'
    return type_str


def timestamp(date_time=None):
    if date_time is None:
        date_time = datetime.utcnow()
    return date_time.strftime('%Y%m%d%H%M%S%f')[:-3]
