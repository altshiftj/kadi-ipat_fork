from flask_wtf import FlaskForm
from wtforms import SelectField, StringField, SubmitField, TextAreaField
from wtforms.validators import DataRequired, Length, ValidationError

from .models import Collection
from kadi.lib.conversion import lower, strip
from kadi.lib.forms import Select2Field, validate_identifier

class _BaseCollectionForm(FlaskForm):
    _constraints = Collection.Meta.constraints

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
        filters=[strip, lower],
        validators=[
            DataRequired(),
            Length(max=_constraints['identifier']['length']['max']),
            validate_identifier,
        ],
        description='Unique identifier of this Collection',
    )

    description = TextAreaField(
        'Description',
        validators=[Length(max=_constraints['description']['length']['max'])],
    )

    visibility = SelectField(
        'Visibility',
        choices=[(v, v.capitalize()) for v in \
                 _constraints['visibility']['values']],
        description='Public visibility grants read permission of this' \
                    ' Collection to every logged in user'
    )

    def __init__(self, *args, **kwargs):
        self.collection = kwargs.pop('collection', None)
        super().__init__(*args, **kwargs)

class NewCollectionForm(_BaseCollectionForm):
    submit = SubmitField('Create Collection')

    def validate_identifier(self, identifier):
        collection = Collection.query.filter_by(
            identifier=identifier.data).first()
        if collection:
            raise ValidationError('Identifier is already in use.')

class EditCollectionForm(_BaseCollectionForm):
    submit = SubmitField('Save changes')

    def validate_identifier(self, identifier):
        collection = Collection.query.filter_by(
            identifier=identifier.data).first()
        if collection and (not self.collection or
                self.collection.identifier != collection.identifier):
            raise ValidationError('Identifier is already in use.')

class LinkObjectsForm(FlaskForm):
    records = Select2Field(
        'Records',
        choices=[],
    )

    groups = Select2Field(
        'Groups',
        choices=[],
    )

    submit = SubmitField('Link objects')

    def validate(self):
        return self.records.data or self.groups.data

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
        choices=[],
    )

    submit = SubmitField('Add permissions')

    def validate(self):
        return self.users.data or self.groups.data
