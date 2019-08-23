from flask_wtf import FlaskForm
from wtforms import (
    BooleanField,
    SelectField,
    StringField,
    SubmitField,
    FileField,
)
from wtforms.validators import DataRequired, Length

from .models import Group
from kadi.lib.conversion import lower, strip
from kadi.lib.forms import (
    check_duplicate_identifier,
    LFTextAreaField,
    Select2Field,
    validate_identifier,
)

class GroupBaseForm(FlaskForm):
    title = StringField(
        'Title',
        filters=[strip],
        validators=[
            DataRequired(),
            Length(max=Group.Meta.constraints['title']['length']['max']),
        ],
    )

    identifier = StringField(
        'Identifier',
        filters=[lower, strip],
        validators=[
            DataRequired(),
            Length(max=Group.Meta.constraints['identifier']['length']['max']),
            validate_identifier,
        ],
        description='Unique identifier of this group.',
    )

    description = LFTextAreaField(
        'Description',
        validators=[Length(max=Group.Meta.constraints
                               ['description']['length']['max'])],
    )

    visibility = SelectField(
        'Visibility',
        choices=[(v, v.capitalize()) for v in
                 Group.Meta.constraints['visibility']['values']],
        description=('Public visibility grants read permission of this group'
                     ' to every logged in user.')
    )

    image = FileField('Image')

    def __init__(self, *args, group=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.group = group

class NewGroupForm(GroupBaseForm):
    submit = SubmitField('Create group')

    def validate_identifier(self, identifier):
        check_duplicate_identifier(identifier, Group, self.group)

class EditGroupForm(GroupBaseForm):
    remove_image = BooleanField('Remove current image')

    submit = SubmitField('Save changes')

    def validate_identifier(self, identifier):
        check_duplicate_identifier(identifier, Group, self.group)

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
