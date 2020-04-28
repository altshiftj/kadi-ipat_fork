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


from datetime import timezone

from kadi.lib.utils import utcnow


def durationformat(seconds):
    """Format a pretty duration string based on an amount of seconds.

    **Example:**

    .. code-block:: python3

        >>> durationformat(12345)
        '3 hours, 25 minutes, 45 seconds'

    :param seconds: The amount of seconds.
    :return: The formatted string.
    """
    if seconds <= 0:
        return '0 seconds'

    units = [
        ('second', 60),
        ('minute', 60),
        ('hour', 24),
        ('day', 7),
        ('week', None),
    ]

    result = ''
    current_value = new_value = seconds

    for unit, factor in units:
        if factor is not None:
            new_value = current_value // factor
            current_value = current_value % factor

        if current_value > 0:
            plural = ''
            if current_value > 1:
                plural = 's'

            result = '{value} {unit}{plural}{rest}'.format(
                value=current_value,
                unit=unit,
                plural=plural,
                rest=', ' + result if result else '',
            )

        current_value = new_value

    return result


def pluralize(string, number, singular='', plural='s'):
    """Pluralize a string based on a number of items.

    :param string: The string to pluralize.
    :param number: The number of items to check for pluralization.
    :param singular: (optional) The string to append in the 'singular' case.
    :param plural: (optional) The string to append in the 'plural' case.
    :return: The pluralized string.
    """
    suffix = singular if number == 1 else plural
    return string + suffix


def pretty_type_name(cls_or_string):
    """Return a pretty type name based on a class or a string.

    :param cls_or_string: A class reference (e.g. ``str``) or a corresponding
        string (e.g. ``'str'``).
    :return: The pretty type name.
    """
    type_str = cls_or_string
    if not isinstance(type_str, str):
        type_str = type_str.__name__

    if type_str == 'str':
        return 'string'
    if type_str == 'int':
        return 'integer'
    if type_str == 'bool':
        return 'boolean'
    if type_str == 'dict':
        return 'dictionary'

    return type_str


def timestamp(date_time=None, include_micro=False):
    """Build a UTC timestamp from a specific date and time.

    The timestamp will be in the form of ``'%Y%m%d%H%M%S'``.

    :param date_time: (optional) A datetime object as specified in Python's
        ``datetime`` module. Defaults to the current time.
    :param include_micro: (optional) Flag indicating wether to include
        microseconds in the timestamp or not.
    :return: The timestamp as string.
    """
    fmt = '%Y%m%d%H%M%S'
    if include_micro:
        fmt += '%f'

    if date_time is None:
        date_time = utcnow()

    date_time = date_time.astimezone(timezone.utc)
    return date_time.strftime(fmt)
