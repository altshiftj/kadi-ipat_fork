import math
import operator
from importlib import import_module

from collections import namedtuple

def find_dict_in_list(list, attr, val):
    for item in list:
        if item.get(attr) == val:
            return item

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
    Pagination = namedtuple(
        'Pagination', ['pages', 'total_pages', 'has_next', 'has_prev'])

    has_next = total > page * per_page
    has_prev = page > 1
    total_pages = math.ceil(total / per_page)
    pages = []
    for i in range(max(page - num_pages // 2, 1), total_pages + 1):
        pages.append(i)
        if len(pages) == num_pages:
            break

    return Pagination(pages, total_pages, has_next, has_prev)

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
    names = string.split('.')
    if len(names) <= 1:
        return None

    try:
        mod = import_module('.'.join(names[:-1]))
    except ImportError:
        return None
    return getattr(mod, names[-1], None)
