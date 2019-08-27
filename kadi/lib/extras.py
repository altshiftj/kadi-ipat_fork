import math
from collections import namedtuple

from .utils import pretty_type_name
from kadi.lib.conversion import normalize

def _str_to_value(string, value_type):
    if string == '':
        return None

    if value_type == 'int':
        return int(string)
    elif value_type == 'float':
        value = float(string)
        # Do not allow special float values.
        if math.isnan(value) or math.isinf(value):
            raise ValueError
        return value
    elif value_type == 'bool':
        if string == 'true':
            return True
        elif string == 'false':
            return False
        raise ValueError
    return string

def _value_to_str(value, value_type):
    if value == None:
        return ''

    if value_type == 'bool':
        if value == True:
            return 'true'
        elif value == False:
            return 'false'
    return str(value)

def validate_extras(extras):
    is_valid = True
    validated_extras = []
    prev_keys = set()

    for key, value, unit, value_type in extras:
        key = normalize(key.strip())
        value = value.strip()
        unit = normalize(unit.strip())

        if not key and not value:
            continue

        if value_type not in ['int', 'float']:
            unit = ''

        extras_dict = {
            'key': {
                'value': key,
                'errors': [],
            },
            'value': {
                'value': value,
                'errors': [],
            },
            'unit': {
                'value': unit,
                'errors': [],
            },
            'type': {
                'value': value_type,
                'errors': [],
            },
        }

        if not key and value:
            extras_dict['key']['errors'].append('Missing key.')
            is_valid = False

        if key in prev_keys:
            extras_dict['key']['errors'].append('Duplicate key.')
            is_valid = False

        if value_type not in ['str', 'int', 'float', 'bool']:
            extras_dict['type']['value'] = 'str'
            extras_dict['type']['errors'].append('Invalid type.')
            is_valid = False
        elif value:
            try:
                _str_to_value(value, value_type)
            except ValueError:
                extras_dict['value']['errors'].append(
                    'Not a valid {}.'.format(pretty_type_name(value_type)))
                is_valid = False

        if key:
            prev_keys.add(key)

        validated_extras.append(extras_dict)

    Extras = namedtuple('Extras', ['is_valid', 'values'])
    return Extras(is_valid, validated_extras)

def to_validated_extras(extras):
    validated_extras = []
    for extra in extras:
        key = extra['key']
        unit = extra['unit'] or ''
        value_type = extra['type']

        value = extra['value']
        value = _value_to_str(value, value_type)

        validated_extras.append({
            'key': {'value': key, 'errors': []},
            'value': {'value': value, 'errors': []},
            'unit': {'value': unit, 'errors': []},
            'type': {'value': value_type, 'errors': []},
        })

    return validated_extras

def from_validated_extras(validated_extras):
    extras = []
    for extra in validated_extras:
        key = extra['key']['value']
        unit = extra['unit']['value'] or None
        value_type = extra['type']['value']

        value = extra['value']['value']
        value = _str_to_value(value, value_type)

        extras.append({
            'key': key,
            'value': value,
            'unit': unit,
            'type': value_type,
        })

    return extras
