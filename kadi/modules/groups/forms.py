from flask_wtf import FlaskForm
from wtforms import (
    BooleanField,
    SelectField,
    StringField,
    SubmitField,
    TextAreaField,
    FileField,
)
from wtforms.validators import DataRequired, Length, ValidationError

from .models import Group
from kadi.ext.db import db
from kadi.lib.conversion import lower, strip
from kadi.lib.forms import Select2Field, validate_identifier

class GroupBaseForm(FlaskForm):
    _constraints = Group.Meta.constraints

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
        description='Unique identifier of this Group',
    )

    description = TextAreaField(
        'Description',
        validators=[Length(max=_constraints['description']['length']['max'])],
    )

    visibility = SelectField(
        'Visibility',
        choices=[(v, v.capitalize()) for v in \
                 _constraints['visibility']['values']],
        description='Public visibility grants read permission of this Group' \
                    ' to every logged in user'
    )

    image = FileField('Image')

    def __init__(self, *args, **kwargs):
        self.group = kwargs.pop('group', None)
        super().__init__(*args, **kwargs)

class NewGroupForm(GroupBaseForm):
    submit = SubmitField('Create Group')

    def validate_identifier(self, identifier):
        group = Group.query.filter_by(identifier=identifier.data).first()
        if group:
            raise ValidationError('Identifier is already in use.')

class EditGroupForm(GroupBaseForm):
    remove_image = BooleanField('Remove current image')

    submit = SubmitField('Save changes')

    def validate_identifier(self, identifier):
        group = Group.query.filter_by(identifier=identifier.data).first()
        if group and (not self.group or
                self.group.identifier != group.identifier):
            raise ValidationError('Identifier is already in use.')

class LinkObjectsForm(FlaskForm):
    records = Select2Field(
        'Records',
        choices=[],
    )

    collections = Select2Field(
        'Collections',
        choices=[],
    )

    submit = SubmitField('Link objects')

    def validate(self):
        return self.records.data or self.collections.data

class AddMembersForm(FlaskForm):
    users = Select2Field(
        'Users',
        choices=[],
        validators=[DataRequired()],
    )

    role = SelectField(
        'Role',
        choices=[],
    )

    submit = SubmitField('Add members')
