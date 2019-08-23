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
from kadi.lib.conversion import replace_newlines

class Select2Field(SelectMultipleField):
    def pre_validate(self, form):
        # Prevent 'not a valid choice' error if field is required.
        pass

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

class ValidateUUID():
    def __init__(self, version=4):
        self.version = version

    @validator
    def __call__(self, form, field):
        validate_uuid(field.data, version=self.version)

class ValidateDate():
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

def check_duplicate_identifier(identifier, model, obj):
    identifier = identifier.data
    if identifier is not None:
        obj_to_check = model.query.filter_by(identifier=identifier).first()

        if obj_to_check and (not obj or obj.identifier != identifier):
            raise ValidationError('Identifier is already in use.')
