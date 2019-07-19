import re
import uuid
from collections import namedtuple
from datetime import datetime

from kadi.lib.exceptions import KadiValidationError

def validate_uuid(uuid_to_test, version=4):
    try:
        uuid.UUID(uuid_to_test, version=version)
    except ValueError:
        raise KadiValidationError('Not a valid UUIDv{}.'.format(str(version)))

def validate_type(value, value_type):
    if not isinstance(value, value_type):
        type_string = str(value_type)
        if value_type == str:
            type_string = 'string'
        elif value_type == int:
            type_string = 'integer'
        elif value_type == float:
            type_string = 'float'
        elif value_type == bool:
            type_string = 'boolean'
        elif value_type == dict:
            type_string = 'dictionary'
        elif value_type == list:
            type_string = 'list'
        elif value_type == tuple:
            type_string = 'tuple'
        raise KadiValidationError('Not a valid {}.'.format(type_string))

def validate_identifier(value):
    if not re.match('^[a-z0-9-_]+$', value):
        raise KadiValidationError('Not a valid identifier, valid are' \
            ' alphanumeric characters, hyphens and underscores.')

def validate_mimetype(value):
    if not re.match('^[a-z]+/[a-zA-Z0-9-+.]+$', value):
        raise KadiValidationError('Not a valid MIME type.')

def validate_username(value):
    if not re.match('^[a-z0-9](-?[a-z0-9]+)*$', value):
        raise KadiValidationError('Not a valid username, valid are' \
            ' alphanumeric characters with single hyphens in between.')

def validate_date(date, fmt='%Y-%m-%d'):
    try:
        datetime.strptime(date, fmt)
    except ValueError:
        raise KadiValidationError('Not a valid date.')

def validate_extras(keys, values):
    is_valid = True
    validated_extras = []
    prev_keys = []

    for key, value in zip(keys, values):
        key = key.strip()
        value = value.strip()

        if not key and not value:
            continue

        extras_dict = {}
        extras_dict['key'] = {'value': key, 'errors': []}
        extras_dict['value'] = {'value': value, 'errors': []}

        if key in prev_keys:
            extras_dict['key']['errors'].append('Duplicate key.')
            is_valid = False
        if not key and value:
            extras_dict['key']['errors'].append('Missing key.')
            is_valid = False
        if key and not value:
            extras_dict['value']['errors'].append('Missing value.')
            is_valid = False
        if key:
            prev_keys.append(key)
        validated_extras.append(extras_dict)

    Extras = namedtuple('Extras', ['is_valid', 'values'])
    return Extras(is_valid, validated_extras)
