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


from flask_wtf import FlaskForm
from wtforms import (
    FileField,
    IntegerField,
    SelectField,
    StringField,
    SubmitField,
)
from wtforms.validators import (
    DataRequired,
    InputRequired,
    Length,
    NumberRange,
    ValidationError,
)

from kadi.lib.conversion import lower, normalize, strip
from kadi.lib.forms import (
    check_duplicate_identifier,
    DynamicMultiSelectField,
    LFTextAreaField,
    TagsField,
    validate_identifier,
    validate_mimetype,
)
from kadi.lib.tags.models import Tag

from .models import Chunk, File, Record


class BaseRecordForm(FlaskForm):
    """Base form class for creating or updating records.

    :param record: A record used for prefilling the form. May be ``None``.
    """

    title = StringField(
        'Title',
        filters=[strip, normalize],
        validators=[
            DataRequired(),
            Length(max=Record.Meta.constraints['title']['length']['max']),
        ],
    )

    identifier = StringField(
        'Identifier',
        filters=[lower, strip],
        validators=[
            DataRequired(),
            Length(max=Record.Meta.constraints['identifier']['length']['max']),
            validate_identifier,
        ],
        description='Unique identifier of this record.',
    )

    description = LFTextAreaField(
        'Description',
        validators=[Length(max=Record.Meta.constraints
                               ['description']['length']['max'])],
    )

    visibility = SelectField(
        'Visibility',
        choices=[(v, v.capitalize()) for v in
                 Record.Meta.constraints['visibility']['values']],
        description=('Public visibility makes the content of this record'
                     ' visible to every logged in user.'),
    )

    tags = TagsField(
        'Tags',
        description='Select from existing tags or create new ones.',
        max_len=Tag.Meta.constraints['name']['length']['max'],
    )

    def __init__(self, record, *args, **kwargs):
        self.record = record
        super().__init__(*args, obj=record, **kwargs)
        if record is not None and not self.is_submitted():
            # Prepopulate the tags field using the tag names.
            self._fields['tags'].data = [tag.name for tag in
                                         record.tags.order_by('name')]


class NewRecordForm(BaseRecordForm):
    """A form for use in creating new records."""

    collections = DynamicMultiSelectField(
        'Collections',
        coerce=int,
        description='Link this record with one or multiple collections.',
    )

    submit = SubmitField('Create record')

    def validate_identifier(self, identifier):
        # pylint: disable=missing-function-docstring
        check_duplicate_identifier(identifier, Record)


class EditRecordForm(BaseRecordForm):
    """A form for use in editing existing records."""

    submit = SubmitField('Save changes')

    def validate_identifier(self, identifier):
        # pylint: disable=missing-function-docstring
        check_duplicate_identifier(identifier, Record, self.record)


class LinkObjectsForm(FlaskForm):
    """A form for use in linking records with collections or groups."""

    collections = DynamicMultiSelectField(
        'Collections',
        coerce=int,
    )

    groups = DynamicMultiSelectField(
        'Groups',
        coerce=int,
    )

    submit = SubmitField('Link resources')

    def validate(self, extra_validators=None):
        success = super().validate(extra_validators=extra_validators)

        if success and (self.collections.data or self.groups.data):
            return True

        return False


class AddPermissionsForm(FlaskForm):
    """A form for use in adding user or group roles to a record."""

    users = DynamicMultiSelectField(
        'Users',
        coerce=int,
    )

    groups = DynamicMultiSelectField(
        'Groups',
        coerce=int,
    )

    role = SelectField(
        'Role',
        choices=[(r, r.capitalize())
                 for r, _ in Record.Meta.permissions['roles']],
    )

    submit = SubmitField('Add permissions')

    def validate(self, extra_validators=None):
        success = super().validate(extra_validators=extra_validators)

        if success and (self.users.data or self.groups.data):
            return True

        return False


class ChunkMetaForm(FlaskForm):
    """A form for use in uploading file chunks.

    :param chunk_count: The total amount of chunks that the file this chunk is
        part of has. Will be used to validate the chunk's index.
    """

    file = FileField(
        validators=[DataRequired()],
    )

    index = IntegerField(
        validators=[InputRequired('Missing data for required field.')]
    )

    size = IntegerField(
        validators=[
            InputRequired('Missing data for required field.'),
            NumberRange(
                min=Chunk.Meta.constraints['size']['range']['min'],
                message='Must be at least %(min)s.',
            ),
        ],
    )

    checksum = StringField(
        filters=[strip],
        validators=[
            Length(max=File.Meta.constraints['name']['length']['max']),
        ],
    )

    def __init__(self, chunk_count, *args, **kwargs):
        self.chunk_count = chunk_count
        super().__init__(*args, **kwargs)

    def validate_index(self, index):
        # pylint: disable=missing-function-docstring
        if index.data < 0 or index.data >= self.chunk_count:
            raise ValidationError('Out of range.')


class EditFileForm(FlaskForm):
    """A form for use in editing file metadata."""

    name = StringField(
        'Filename',
        filters=[strip, normalize],
        validators=[
            DataRequired(),
            Length(max=File.Meta.constraints['name']['length']['max']),
        ],
    )

    mimetype = StringField(
        'MIME type',
        filters=[lower, strip, normalize],
        validators=[
            DataRequired(),
            Length(max=File.Meta.constraints['mimetype']['length']['max']),
            validate_mimetype,
        ],
    )

    description = LFTextAreaField(
        'Description',
        validators=[Length(max=File.Meta.constraints
                               ['description']['length']['max'])],
    )

    submit = SubmitField('Save changes')
