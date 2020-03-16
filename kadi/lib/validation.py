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


import re
import uuid
from datetime import datetime
from functools import wraps

from .exceptions import KadiValidationError
from .format import pretty_type_name


def validator(exception_class):
    """Decorator to wrap a validation function.

    Handles errors of type :class:`.KadiValidationError` and reraises another
    customizable exception using the same message.

    :param exception_class: The exception to raise in case of validation
        failure.
    """

    def decorator(func):
        @wraps(func)
        def decorated_validator(*args, **kwargs):
            try:
                func(*args, **kwargs)
            except KadiValidationError as e:
                raise exception_class(str(e))

        return decorated_validator

    return decorator


def validate_type(value, type_value):
    """Validate a value against a specific type.

    :param value: The value to validate.
    :param type_value: The type to check.
    :raises KadiValidationError: If the validation fails.
    """
    if not isinstance(value, type_value):
        raise KadiValidationError('Not a valid {}.'
                                  .format(pretty_type_name(type_value)))


def validate_date(date, fmt='%Y-%m-%d'):
    """Validate a string agains a specific date format.

    :param date: The date string.
    :param fmt: (optional) The date format as specified in Python's
        ``datetime`` module.
    :raises KadiValidationError: If the validation fails.
    """
    try:
        datetime.strptime(date, fmt)
    except ValueError:
        raise KadiValidationError('Not a valid date.')


def validate_uuid(uuid_string, version=4):
    """Validate a string agains a specific UUID version.

    :param uuid_string: The UUID string.
    :param version: (optional) The UUID version.
    :raises KadiValidationError: If the validation fails.
    """
    try:
        uuid.UUID(uuid_string, version=version)
    except ValueError:
        raise KadiValidationError('Not a valid UUIDv{}.'.format(str(version)))


def validate_identifier(value):
    """Validate the format of an 'identifier'.

    Identifiers are used in multiple objects and resources (e.g. records) to
    give them a unique identification. An identifier is restricted to
    alphanumeric characters, hyphens and underscores.

    :param value: The identifier string.
    :raises KadiValidationError: If the validation fails.
    """
    if not re.match('^[a-z0-9-_]+$', value):
        raise KadiValidationError('Not a valid identifier, valid are'
                                  ' alphanumeric characters, hyphens and'
                                  ' underscores.')


def validate_mimetype(value):
    """Validate format of a MIME type.

    A MIME type has to start with at least one alphabetical character, followed
    by a forward slash, followed by alphanumeric characters or the special
    characters ``'-'``, ``'+'`` or ``'.'``.

    :param value: The MIME type string.
    :raises KadiValidationError: If the validation fails.
    """
    if not re.match('^[a-z]+/[a-z0-9-+.]+$', value):
        raise KadiValidationError('Not a valid MIME type.')


def validate_username(value):
    """Validate format of a local username.

    Local usernames are restricted to alphanumeric characters with single
    hyphens in between.

    :param value: The username string.
    :raises KadiValidationError: If the validation fails.
    """
    if not re.match('^[a-z0-9](-?[a-z0-9]+)*$', value):
        raise KadiValidationError('Not a valid username, valid are'
                                  ' alphanumeric characters with single'
                                  ' hyphens in between.')
