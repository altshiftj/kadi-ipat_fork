from flask import current_app
from flask_wtf import FlaskForm
from wtforms import (
    IntegerField,
    SelectField,
    StringField,
    SubmitField,
    TextAreaField,
)
from wtforms.validators import (
    DataRequired,
    InputRequired,
    Length,
    ValidationError,
)

from .models import File, Record
from kadi.lib.conversion import lower, strip
from kadi.ext.db import db
from kadi.lib.forms import (
    Select2Field,
    validate_identifier,
    validate_mimetype,
    ValidateUUID,
)
from kadi.modules.records.models import Record

class _BaseRecordForm(FlaskForm):
    _constraints = Record.Meta.constraints

    title = StringField(
        'Title',
        filters=[strip],
        validators=[
            DataRequired(),
            Length(max=_constraints['title']['length']['max']),
        ],
    )

    identifier = StringField(
        'Identifier',
        filters=[lower, strip],
        validators=[
            DataRequired(),
            Length(max=_constraints['identifier']['length']['max']),
            validate_identifier,
        ],
        description='Unique identifier of this Record',
    )

    description = TextAreaField(
        'Description',
        validators=[Length(max=_constraints['description']['length']['max'])],
    )

    visibility = SelectField(
        'Visibility',
        choices=[(v, v.capitalize()) for v in \
                 _constraints['visibility']['values']],
        description='Public visibility grants read permission of this Record' \
                    ' to every logged in user'
    )

    def __init__(self, *args, **kwargs):
        self.record = kwargs.pop('record', None)
        super().__init__(*args, **kwargs)

class NewRecordForm(_BaseRecordForm):
    submit = SubmitField('Create Record')

    def validate_identifier(self, identifier):
        record = Record.query.filter_by(identifier=identifier.data).first()
        if record:
            raise ValidationError('Identifier is already in use.')

class EditRecordForm(_BaseRecordForm):
    submit = SubmitField('Save changes')

    def validate_identifier(self, identifier):
        record = Record.query.filter_by(identifier=identifier.data).first()
        if record and (not self.record or
                self.record.identifier != record.identifier):
            raise ValidationError('Identifier is already in use.')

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
    _constraints = File.Meta.constraints

    id = StringField(
        validators=[
            DataRequired(),
            ValidateUUID(version=4),
        ],
    )

    filename = StringField(
        filters=[strip],
        validators=[
            DataRequired(),
            Length(max=_constraints['name']['length']['max']),
        ],
    )

    filesize = IntegerField(validators=[InputRequired()])

    chunkindex = IntegerField(validators=[InputRequired()])

    chunkcount = IntegerField(validators=[InputRequired()])

    def validate_filesize(self, filesize):
        max_filesize = current_app.config['MAX_FILESIZE']
        if filesize.data > max_filesize:
            raise ValidationError('Maximum file size exceeded.')

class EditFileForm(FlaskForm):
    _constraints = File.Meta.constraints

    name = StringField(
        'Filename',
        filters=[strip],
        validators=[
            DataRequired(),
            Length(max=_constraints['name']['length']['max']),
        ],
    )

    mimetype = StringField(
        'MIME type',
        filters=[lower, strip],
        validators=[
            DataRequired(),
            Length(max=_constraints['mimetype']['length']['max']),
            validate_mimetype,
        ],
    )

    description = TextAreaField(
        'Description',
        validators=[Length(max=_constraints['description']['length']['max'])],
    )

    submit = SubmitField('Save changes')
