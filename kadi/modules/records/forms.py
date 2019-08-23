from flask_wtf import FlaskForm
from wtforms import (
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

from .models import Chunk, File, Record
from kadi.lib.conversion import lower, strip
from kadi.lib.forms import (
    check_duplicate_identifier,
    LFTextAreaField,
    Select2Field,
    validate_identifier,
    validate_mimetype,
)
from kadi.modules.records.models import Record

class _BaseRecordForm(FlaskForm):
    title = StringField(
        'Title',
        filters=[strip],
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
        description=('Public visibility grants read permission of this record'
                     ' to every logged in user.')
    )

    def __init__(self, *args, record=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.record = record

class NewRecordForm(_BaseRecordForm):
    submit = SubmitField('Create record')

    def validate_identifier(self, identifier):
        check_duplicate_identifier(identifier, Record, self.record)

class EditRecordForm(_BaseRecordForm):
    submit = SubmitField('Save changes')

    def validate_identifier(self, identifier):
        check_duplicate_identifier(identifier, Record, self.record)

class LinkObjectsForm(FlaskForm):
    collections = Select2Field(
        'Collections',
        choices=[],
    )

    groups = Select2Field(
        'Groups',
        choices=[],
    )

    submit = SubmitField('Link objects')

    def validate(self):
        return self.collections.data or self.groups.data

class AddPermissionsForm(FlaskForm):
    users = Select2Field(
        'Users',
        choices=[],
    )

    groups = Select2Field(
        'Groups',
        choices=[],
    )

    role = SelectField(
        'Role',
        choices=[(r, r.capitalize()) for r, _ in Record.Meta.roles],
    )

    submit = SubmitField('Add permissions')

    def validate(self):
        return self.users.data or self.groups.data

class ChunkMetaForm(FlaskForm):
    required_msg = 'Missing data for required field.'
    range_msg = 'Must be at least %(min)s.'

    index = IntegerField(validators=[InputRequired(required_msg)])

    size = IntegerField(
        validators=[
            InputRequired(required_msg),
            NumberRange(
                min=Chunk.Meta.constraints['size']['range']['min'],
                message=range_msg,
            ),
        ],
    )

    checksum = StringField()

    def __init__(self, file, *args, **kwargs):
        self.file = file
        super().__init__(*args, **kwargs)

    def validate_index(self, index):
        if index.data < 0 or index.data >= self.file.chunk_count:
            raise ValidationError('Out of range.')

class EditFileForm(FlaskForm):
    name = StringField(
        'Filename',
        filters=[strip],
        validators=[
            DataRequired(),
            Length(max=File.Meta.constraints['name']['length']['max']),
        ],
    )

    mimetype = StringField(
        'MIME type',
        filters=[lower, strip],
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
        render_kw={'rows': 5},
    )

    submit = SubmitField('Save changes')
