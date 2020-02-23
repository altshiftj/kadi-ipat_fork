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


from marshmallow import fields, validates_schema, ValidationError

from kadi.lib.conversion import normalize, strip
from kadi.lib.exceptions import KadiValidationError
from kadi.lib.format import pretty_type_name
from kadi.lib.schemas import KadiSchema, NonEmptyStr
from kadi.lib.utils import is_special_float, named_tuple
from kadi.lib.validation import validate_type


class ExtraSchema(KadiSchema):
    """Schema to (de)serialize extra record metadata.

    Can be used for single extra dictionaries or lists thereof. When
    deserializing, also does all conversion, validation and type inference. See
    also :attr:`.Record.extras`.
    """

    key = NonEmptyStr(required=True, filters=[strip, normalize])

    value = fields.Raw(missing=None, allow_none=True)

    unit = NonEmptyStr(missing=None, filters=[strip, normalize])

    type = NonEmptyStr(filters=[strip])

    @validates_schema()
    def _validates_schema(self, data, **kwargs):
        if not isinstance(data, list):
            data = [data]

        prev_keys = set()

        for extra in data:
            key = extra['key']
            value = extra['value']
            unit = extra.get('unit')
            type_value = extra.get('type')

            if key in prev_keys:
                raise ValidationError("Duplicate key: '{}'".format(key), 'key')

            prev_keys.add(key)

            # Try to infer the value type.
            if value is not None and type_value is None:
                type_value = extra['type'] = type(value).__name__

            if value is None and type_value is None:
                raise ValidationError('Cannot infer type, provide either a'
                                      ' type or value.', 'value')

            if type_value not in ['str', 'int', 'float', 'bool']:
                raise ValidationError('Invalid type.', 'type')

            # Make sure to not allow special float values.
            if (value is not None and type(value).__name__ != type_value
                    or (type_value == 'float' and is_special_float(value))):
                raise ValidationError(
                    'Not a valid {}.'.format(pretty_type_name(type_value)),
                    'value',
                )

            if unit is not None and type_value not in ['int', 'float']:
                raise ValidationError('Cannot be used together with {}.'
                                      .format(pretty_type_name(type_value)),
                                      'unit')


class Extras(fields.Field):
    """Convenienve field to (de)serialize extra record metadata.

    Mainly uses :class:`ExtraSchema` for deserialization. See also
    :attr:`.Record.extras`.
    """

    def _deserialize(self, value, attr, data, **kwargs):
        try:
            validate_type(value, list)
        except KadiValidationError as e:
            raise ValidationError(str(e))

        errors = {}
        for index, extra in enumerate(value):
            try:
                validate_type(extra, dict)
            except KadiValidationError as e:
                errors[index] = [str(e)]

        if errors:
            raise ValidationError(errors)

        return ExtraSchema(many=True).load(value)


def _str_to_value(string, type_value):
    if string == '':
        return None

    if type_value == 'int':
        return int(string)

    if type_value == 'float':
        value = float(string)
        # Do not allow special float values.
        if is_special_float(value):
            raise ValueError

        return value

    if type_value == 'bool':
        if string == 'true':
            return True
        if string == 'false':
            return False

        raise ValueError

    return string


def _value_to_str(value, type_value):
    if value is None:
        return ''

    if type_value == 'bool':
        if value == True:
            return 'true'

        if value == False:
            return 'false'

    if type_value == 'float':
        # Use the scientific notation by converting to float first.
        value = float(value)

    return str(value)


def validate_formdata(formdata):
    """Validate form data of extra record metadata.

    Form data needs some special handling, mainly since everything is a string.
    For general validation of extras, :class:`ExtraSchema` is more suitable.
    See also :attr:`.Record.extras`.

    :param formdata: Iterable of tuples with the extras as strings in the form
        of ``(key, value, unit, type)``.
    :return: An object with the following two attributes:

        - **is_valid**: ``True`` if the extras are valid, ``False`` otherwise.
        - **values**: A list of the validated extras in the following form:

            .. code-block:: python3

                [
                    {
                        'key': {'value': 'foo', 'errors': []},
                        'value': {'value': '1', 'errors': []},
                        'unit': {'value': '', 'errors': []},
                        'type': {'value': 'int', 'errors': []},
                    }
                ]

         Each entry contains the string values and additionally a list of
         errors which may be shown to the user. The values may have been
         modified in the validation process (e.g. surrounding whitespaces are
         stripped) and may be used to repopulate the form fields again.
    """
    is_valid = True
    validated_extras = []
    prev_keys = set()


    for key, value, unit, type_value in formdata:
        key = normalize(key.strip())
        unit = normalize(unit.strip())

        if not key and not value:
            continue

        if type_value not in ['int', 'float']:
            unit = ''

        extras_dict = {
            'key': {'value': key, 'errors': []},
            'value': {'value': value, 'errors': []},
            'unit': {'value': unit, 'errors': []},
            'type': {'value': type_value, 'errors': []},
        }

        if not key and value:
            extras_dict['key']['errors'].append('Missing required value.')
            is_valid = False

        if key in prev_keys:
            extras_dict['key']['errors'].append('Duplicate value.')
            is_valid = False

        if type_value not in ['str', 'int', 'float', 'bool']:
            extras_dict['type']['value'] = 'str'
            extras_dict['type']['errors'].append('Invalid type.')
            is_valid = False

        elif value:
            try:
                _str_to_value(value, type_value)
            except ValueError:
                extras_dict['value']['errors'].append(
                    'Not a valid {}.'.format(pretty_type_name(type_value)))
                is_valid = False

        if key:
            prev_keys.add(key)

        validated_extras.append(extras_dict)

    return named_tuple(
        'Extras',
        is_valid=is_valid,
        values=validated_extras,
    )


def from_validated_extras(validated_extras):
    """Convert validated extra record metadata to data suitable for persisting.

    :param validated_extras: Validated extra record metadata in the form
        returned by :func:`validate_formdata`.
    :return: The converted data. See :attr:`.Record.extras`.
    """
    extras = []
    for extra in validated_extras:
        key = extra['key']['value']
        unit = extra['unit']['value'] or None
        type_value = extra['type']['value']

        value = extra['value']['value']
        value = _str_to_value(value, type_value)

        extras.append({
            'key': key,
            'value': value,
            'unit': unit,
            'type': type_value,
        })

    return extras


def to_validated_extras(extras):
    """Convert extra record metadata to validated data suitable for forms.

    :param extras: The extra record metadata. See :attr:`.Record.extras`.
    :return: The converted data in the form returned by
        :func:`validate_formdata`.
    """
    validated_extras = []
    for extra in extras:
        key = extra['key']
        unit = extra['unit'] or ''
        type_value = extra['type']

        value = extra['value']
        value = _value_to_str(value, type_value)

        validated_extras.append({
            'key': {'value': key, 'errors': []},
            'value': {'value': value, 'errors': []},
            'unit': {'value': unit, 'errors': []},
            'type': {'value': type_value, 'errors': []},
        })

    return validated_extras
