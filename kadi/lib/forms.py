from functools import wraps

from wtforms import SelectMultipleField, TextAreaField
from wtforms.validators import ValidationError

from .exceptions import KadiValidationError
from .validation import (
    validate_date,
    validate_identifier as _validate_identifier,
    validate_mimetype as _validate_mimetype,
    validate_username as _validate_username,
    validate_uuid,
)
from kadi.lib.conversion import lower, normalize, replace_newlines, strip


class DynamicMultiSelectField(SelectMultipleField):
    def pre_validate(self, form):
        # Prevent 'not a valid choice' error.
        pass


class TagsField(DynamicMultiSelectField):
    def __init__(self, *args, max=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.max = max

    def validate(self, *args, **kwargs):
        super().validate(*args, **kwargs)
        if self.max is not None:
            for value in self.data:
                if not value:
                    self.errors = ['Tags must not be empty.']
                    return False
                elif len(value) > self.max:
                    self.errors = ['Tags must be smaller than {} characters.'
                                   .format(self.max)]
                    return False
        return True

    def process_formdata(self, valuelist):
        super().process_formdata(valuelist)
        data = []
        for value in self.data:
            for converter in [lower, strip, normalize]:
                value = converter(value)
            data.append(value)
        self.data = data


# TextArea field that converts \r\n to \n.
class LFTextAreaField(TextAreaField):
    def process(self, *args, **kwargs):
        super().process(*args, **kwargs)
        self.data = replace_newlines(self.data)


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
    def __call__(self, form, field):
        validate_uuid(field.data, version=self.version)


class ValidateDate:
    def __init__(self, fmt='%Y-%m-%d'):
        self.fmt = fmt

    @validator
    def __call__(self, form, field):
        validate_date(field.data, fmt=self.fmt)


@validator
def validate_identifier(form, field):
    _validate_identifier(field.data)


@validator
def validate_mimetype(form, field):
    _validate_mimetype(field.data)


@validator
def validate_username(form, field):
    _validate_username(field.data)


def check_duplicate_identifier(identifier, model, obj=None):
    identifier = identifier.data
    if identifier is not None:
        obj_to_check = model.query.filter_by(identifier=identifier).first()

        if obj_to_check and (not obj or obj.identifier != identifier):
            raise ValidationError('Identifier is already in use.')
