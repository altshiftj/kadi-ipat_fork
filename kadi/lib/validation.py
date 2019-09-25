import re
import uuid
from datetime import datetime

from .exceptions import KadiValidationError
from .utils import pretty_type_name


def validate_type(value, value_type, name=None):
    if not isinstance(value, value_type):
        raise KadiValidationError(
          'Not a valid {}.'.format(pretty_type_name(value_type)),
          name=name,
        )


def validate_date(date, fmt='%Y-%m-%d'):
    try:
        datetime.strptime(date, fmt)
    except ValueError:
        raise KadiValidationError('Not a valid date.')


def validate_uuid(uuid_to_test, version=4):
    try:
        uuid.UUID(uuid_to_test, version=version)
    except ValueError:
        raise KadiValidationError('Not a valid UUIDv{}.'.format(str(version)))


def validate_identifier(value):
    if not re.match('^[a-z0-9-_]+$', value):
        raise KadiValidationError('Not a valid identifier, valid are'
                                  ' alphanumeric characters, hyphens and'
                                  ' underscores.')


def validate_mimetype(value):
    if not re.match('^[a-z]+/[a-z0-9-+.]+$', value):
        raise KadiValidationError('Not a valid MIME type.')


def validate_username(value):
    if not re.match('^[a-z0-9](-?[a-z0-9]+)*$', value):
        raise KadiValidationError('Not a valid username, valid are'
                                  ' alphanumeric characters with single'
                                  ' hyphens in between.')
