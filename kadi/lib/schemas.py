from functools import wraps

from flask import abort
from marshmallow import (
    fields,
    pre_load,
    Schema,
    validates_schema,
    ValidationError,
)

from .conversion import normalize, strip
from .exceptions import KadiValidationError
from .validation import (
    validate_identifier as _validate_identifier,
    validate_mimetype as _validate_mimetype,
    validate_type,
    validate_username as _validate_username,
    validate_uuid,
)
from .utils import find_dict_in_list, pretty_type_name
from kadi.modules.errors.utils import json_error_response

class KadiSchema(Schema):
    def load_or_400(self, data):
        if data is None:
            abort(json_error_response(400, description='Missing JSON body.'))

        try:
            data = self.load(data)
        except ValidationError as e:
            abort(json_error_response(400, errors=e.messages))
        return data

class KadiField():
    def __init__(self, *args, filters=None, **kwargs):
        super().__init__(*args, **kwargs)
        # Allow filters similar to forms, unfortunately only works on custom
        # fields.
        self.filters = filters if filters is not None else []

    def _pre_deserialization(self, value):
        return value

    def _deserialization(self, value):
        return value

    def _deserialize(self, value, attr, data, **kwargs):
        try:
            value = self._pre_deserialization(value)

            for _filter in self.filters:
                value = _filter(value)

            return self._deserialization(value)
        except KadiValidationError as e:
            raise ValidationError(str(e))

class NonEmptyStr(KadiField, fields.Str):
    def _pre_deserialization(self, value):
        validate_type(value, str)
        if not value.strip():
            raise ValidationError('String must not be empty.')
        return value

class Extras(KadiField, fields.Field):

    class ExtraSchema(KadiSchema):

        key = NonEmptyStr(required=True, filters=[strip, normalize])

        value = fields.Raw(missing=None, allow_none=True)

        unit = NonEmptyStr(filters=[strip, normalize], missing=None)

        type = NonEmptyStr(filters=[strip])

        @pre_load
        def infer_type(self, data, **kwargs):
            value = data.get('value')
            if value is not None and data.get('type') is None:
                data['type'] = type(value).__name__
            return data

        @validates_schema
        def validate_schema(self, data, **kwargs):
            value = data['value']
            unit = data['unit']
            value_type = data.get('type')

            if value is None and value_type is None:
                raise ValidationError('Cannot infer type, provide either a'
                                      ' type or value.', 'value')

            if value_type not in ['str', 'int', 'float', 'bool']:
                raise ValidationError('Invalid type.', 'type')

            if value is not None and type(value).__name__ != value_type:
                raise ValidationError(
                    'Not a valid {}.'.format(pretty_type_name(value_type)),
                    'value',
                )

            if unit is not None and value_type not in ['int', 'float']:
                raise ValidationError('Cannot be used together with {}.'
                                      .format(pretty_type_name(value_type)),
                                      'unit')

    def _pre_deserialization(self, values):
        validate_type(values, list)
        return values

    def _deserialization(self, values):
        errors = {}
        for index, extra in enumerate(values):
            try:
                validate_type(extra, dict)
            except KadiValidationError as e:
                errors[index] = [str(e)]

        if errors:
            raise ValidationError(errors)

        data = self.ExtraSchema(many=True).load_or_400(values)

        extras = []
        for extra in data:
            if find_dict_in_list(extras, 'key', extra['key']) is None:
                extras.append(extra)

        return extras

def validator(func):
    @wraps(func)
    def decorated_validator(*args, **kwargs):
        try:
            func(*args, **kwargs)
        except KadiValidationError as e:
            raise ValidationError(str(e))
    return decorated_validator

class ValidateUUID():
    def __init__(self, version=4):
        self.version = version

    @validator
    def __call__(self, value):
        validate_uuid(value, version=self.version)

@validator
def validate_identifier(value):
    _validate_identifier(value)

@validator
def validate_mimetype(value):
    _validate_mimetype(value)

@validator
def validate_username(value):
    _validate_username(value)

def check_duplicate_identifier(data, model, obj):
    identifier = data.get('identifier', None)
    if identifier is not None:
        obj_to_check = model.query.filter_by(identifier=identifier).first()

        if obj_to_check and (not obj or obj.identifier != identifier):
            raise ValidationError(
                'Identifier is already in use.',
                field_names=['identifier'],
            )
