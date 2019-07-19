from functools import wraps

from flask import abort
from marshmallow import fields, Schema, ValidationError

from kadi.lib.conversion import extras_to_dict
from kadi.lib.exceptions import KadiValidationError
from kadi.lib.validation import (
    validate_extras,
    validate_identifier as _validate_identifier,
    validate_mimetype as _validate_mimetype,
    validate_type,
    validate_username as _validate_username,
    validate_uuid,
)
from kadi.modules.errors.util import json_error_response

class KadiSchema(Schema):
    def __init__(self, *args, **kwargs):
        self.required = kwargs.pop('required', None)
        super().__init__(*args, **kwargs)

        if self.required is not None:
            for name, field in self.declared_fields.items():
                field.required = name in self.required

    def load_or_400(self, data):
        if data is None:
            abort(json_error_response(400, description='Missing JSON body.'))

        data, errors = self.load(data)
        if errors:
            abort(json_error_response(400, errors=errors))
        return data

class KadiField():
    def __init__(self, *args, **kwargs):
        self.filters = kwargs.pop('filters', [])
        super().__init__(*args, **kwargs)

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
            raise KadiValidationError('String must not be empty.')
        return value

class Extras(KadiField, fields.Dict):
    def _pre_deserialization(self, value):
        validate_type(value, dict)
        return value

    def _deserialization(self, value):
        result = {}
        for k, v in value.items():
            result[k] = str(v)

        validated_extras = validate_extras(result.keys(), result.values())
        if not validated_extras.is_valid:
            raise ValidationError(validated_extras.values)

        return extras_to_dict(validated_extras.values)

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
