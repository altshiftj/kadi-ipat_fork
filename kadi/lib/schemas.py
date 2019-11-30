from functools import wraps

from flask import abort
from marshmallow import fields, Schema, ValidationError

from .exceptions import KadiValidationError
from .validation import (
    validate_identifier as _validate_identifier,
    validate_mimetype as _validate_mimetype,
    validate_type,
    validate_uuid,
)
from .utils import find_dict_in_list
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


class CustomDeserializationMixin:
    def __init__(self, *args, filters=None, **kwargs):
        super().__init__(*args, **kwargs)
        # Allow filters similar to forms.
        self.filters = filters if filters is not None else []

    def _deserialize_pre_filter(self, value):
        return value

    def _deserialize_post_filter(self, value):
        return value

    def _apply_filters(self, value):
        for _filter in self.filters:
            value = _filter(value)
        return value

    def _deserialize(self, value, attr, data, **kwargs):
        try:
            value = self._deserialize_pre_filter(value)
            value = self._apply_filters(value)
            return self._deserialize_post_filter(value)
        except KadiValidationError as e:
            raise ValidationError(str(e))


class NonEmptyStr(CustomDeserializationMixin, fields.Str):
    def _deserialize_pre_filter(self, value):
        validate_type(value, str)
        if not value.strip():
            raise ValidationError('String must not be empty.')
        return value


class Extras(CustomDeserializationMixin, fields.Field):
    def _deserialize_pre_filter(self, values):
        validate_type(values, list)
        return values

    def _deserialize_post_filter(self, values):
        from kadi.lib.extras import ExtraSchema

        errors = {}
        for index, extra in enumerate(values):
            try:
                validate_type(extra, dict)
            except KadiValidationError as e:
                errors[index] = [str(e)]

        if errors:
            raise ValidationError(errors)

        data = ExtraSchema(many=True).load(values)

        extras = []
        for extra in data:
            if find_dict_in_list(extras, 'key', extra['key']) is None:
                extras.append(extra)

        return extras


class SortedPluck(fields.Pluck):
    def _serialize(self, *args, **kwargs):
        ret = super()._serialize(*args, **kwargs)
        if isinstance(ret, list):
            return sorted(ret)
        return ret


def validator(func):
    @wraps(func)
    def decorated_validator(*args, **kwargs):
        try:
            func(*args, **kwargs)
        except KadiValidationError as e:
            raise ValidationError(str(e))
    return decorated_validator


class ValidateUUID:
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


def check_duplicate_identifier(data, model, obj):
    identifier = data.get('identifier', None)
    if identifier is not None:
        obj_to_check = model.query.filter_by(identifier=identifier).first()

        if obj_to_check and (not obj or obj.identifier != identifier):
            raise ValidationError(
                'Identifier is already in use.',
                field_names=['identifier'],
            )
