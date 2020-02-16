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


from wtforms import SelectMultipleField, TextAreaField
from wtforms.validators import ValidationError

from .conversion import lower, normalize, strip
from .validation import (
    validate_date,
    validate_identifier as _validate_identifier,
    validate_mimetype as _validate_mimetype,
    validate_username as _validate_username,
    validate_uuid,
    validator,
)


class DynamicMultiSelectField(SelectMultipleField):
    """Custom multi select field for dynamically generated selections."""

    def pre_validate(self, form):
        """Does nothing to prevent 'not a valid choice' error."""


class TagsField(DynamicMultiSelectField):
    """Custom multi select field with support for 'tagging'.

    Tagging allows putting in custom values in a multi select field.

    :param max_len: (optional) The maximum length of a tag.
    """

    def __init__(self, *args, max_len=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.max_len = max_len

    def post_validate(self, form, validation_stopped):
        """Validate each tag.

        Does not allow empty tags and optionally checks their maximum length as
        well.
        """
        for value in self.data:
            if not value:
                self.errors = ['Tags must not be empty.']
                return False

            if self.max_len is not None and len(value) > self.max_len:
                self.errors = ['Tags must be smaller than {} characters.'
                               .format(self.max_len)]
                return False

        return True

    def process_formdata(self, valuelist):
        """Convert each tag to lowercase and remove/normalize whitespace."""
        super().process_formdata(valuelist)

        data = []
        for value in self.data:
            for converter in [lower, strip, normalize]:
                value = converter(value)
            data.append(value)
        self.data = data


class LFTextAreaField(TextAreaField):
    r"""Custom text area field that converts *CR LF* to *LF*."""

    def process_formdata(self, valuelist):
        r"""Convert each occurence of \\r\\n to \\n."""
        super().process_formdata(valuelist)

        if self.data is not None:
            self.data = self.data.replace('\r\n', '\n')


class ValidateUUID:
    """Validate a UUID of a specific version in a form field.

    :param version: (optional) The UUID version.
    """

    def __init__(self, version=4):
        self.version = version

    @validator(ValidationError)
    def __call__(self, form, field):
        validate_uuid(field.data, version=self.version)


class ValidateDate:
    """Validate a date string in a form field.

    :param fmt: (optional) The date format as specified in Python's
        ``datetime`` module.
    """

    def __init__(self, fmt='%Y-%m-%d'):
        self.fmt = fmt

    @validator(ValidationError)
    def __call__(self, form, field):
        validate_date(field.data, fmt=self.fmt)


@validator(ValidationError)
def validate_identifier(form, field):
    """Validate an identifier in a form field.

    Uses :func:`kadi.lib.validation.validate_identifier`.

    :param form: The form object.
    :param field: The field object.
    """
    _validate_identifier(field.data)


@validator(ValidationError)
def validate_mimetype(form, field):
    """Validate a MIME type in a form field.

    Uses :func:`kadi.lib.validation.validate_mimetype`.

    :param form: The form object.
    :param field: The field object.
    """
    _validate_mimetype(field.data)


@validator(ValidationError)
def validate_username(form, field):
    """Validate a local username in a form field.

    Uses :func:`kadi.lib.validation.validate_username`.

    :param form: The form object.
    :param field: The field object.
    """
    _validate_username(field.data)


def check_duplicate_identifier(field, model, obj=None):
    """Check for a duplicate identifier in a form field.

    Has to be called manually after the usual validation as further arguments
    are needed for this check.

    :param field: The identifier field.
    :param model: The model the check the identifier in.
    :param obj: (optional) The current object if editing an existing one.
    """
    identifier = field.data
    if identifier is not None:
        obj_to_check = model.query.filter_by(identifier=identifier).first()

        if obj_to_check and (not obj or obj.identifier != identifier):
            raise ValidationError('Identifier is already in use.')
