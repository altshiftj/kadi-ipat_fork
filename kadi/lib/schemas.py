from flask import abort
from marshmallow import fields, Schema, ValidationError

from .exceptions import KadiValidationError
from .validation import (
    validate_identifier as _validate_identifier,
    validate_mimetype as _validate_mimetype,
    validate_type,
    validate_uuid,
    validator,
)
from kadi.modules.errors.utils import json_error_response


class KadiSchema(Schema):
    """Base class for all schemas."""

    def load_or_400(self, data):
        """Try to deserialize the given input.

        Will try to deserialize/load the given input data using the schemas
        ``load`` method. If the validation fails, automatically abort the
        current request with status code 400 and the corresponding error
        response as JSON.

        :param data: The input to deserialize
        :return: The deserialized input.
        """
        if data is None:
            abort(json_error_response(400, description='Missing JSON body.'))

        try:
            data = self.load(data)
        except ValidationError as e:
            abort(json_error_response(400, errors=e.messages))

        return data


class CustomFieldMixin:
    """Mixin for custom schema fields.

    Allows to set custom filter functions to further convert the output after
    (de)serialization.

    :param filters: (optional) List of filter/conversion functions.
    """

    def __init__(self, *args, filters=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.filters = filters if filters is not None else []

    def apply_filters(self, value):
        """Apply all custom filters of a field on a value.

        :param value: The value to apply the filters on.
        :return: The converted value.
        """
        for _filter in self.filters:
            value = _filter(value)

        return value


class NonEmptyStr(CustomFieldMixin, fields.Str):
    """String field that does not allow empty or whitespace only strings."""

    def _deserialize(self, *args, **kwargs):
        output = super()._deserialize(*args, **kwargs)

        if not output.strip():
            raise ValidationError('String must not be empty.')

        return self.apply_filters(output)


class Extras(CustomFieldMixin, fields.Field):
    """Convenienve field to (de)serialize record extra metadata.

    Mainly uses :class:`kadi.lib.extras.ExtraSchema` for deserialization. See
    also :attr:`.Record.extras`.
    """

    def _deserialize(self, value, *args, **kwargs):
        from .extras import ExtraSchema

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


class SortedPluck(CustomFieldMixin, fields.Pluck):
    """Pluck field that sorts it's serialized output.

    Only applies sorting if the output is a list. The list entries have to be
    sortable.
    """

    def _serialize(self, *args, **kwargs):
        output = super()._serialize(*args, **kwargs)

        if isinstance(output, list):
            return sorted(output)

        return output


class ValidateUUID:
    """Validate a UUID of a specific version in a schema field.

    :param version: (optional) The UUID version.
    """

    def __init__(self, version=4):
        self.version = version

    @validator(ValidationError)
    def __call__(self, value):
        validate_uuid(value, version=self.version)


@validator(ValidationError)
def validate_identifier(value):
    """Validate an identifier in a schema field.

    Uses :func:`kadi.lib.validation.validate_identifier`.

    :param value: The field value.
    """
    _validate_identifier(value)


@validator(ValidationError)
def validate_mimetype(value):
    """Validate a MIME type in a schema field.

    Uses :func:`kadi.lib.validation.validate_mimetype`.

    :param value: The field value.
    """
    _validate_mimetype(value)


def check_duplicate_identifier(data, model, obj):
    """Check for a duplicate identifier in a schema.

    Has to be called manually after the usual validation as further arguments
    are needed for this check.

    :param data: The schema's data.
    :param model: The model the check the identifier in.
    :param obj: (optional) The current object if editing an existing one.
    """
    identifier = data.get('identifier', None)
    if identifier is not None:
        obj_to_check = model.query.filter_by(identifier=identifier).first()

        if obj_to_check and (not obj or obj.identifier != identifier):
            raise ValidationError(
                'Identifier is already in use.',
                'identifier',
            )
