from datetime import datetime

from flask_wtf import FlaskForm
from wtforms import (
    BooleanField,
    FileField,
    PasswordField,
    StringField,
    SubmitField,
    TextAreaField,
)
from wtforms.validators import (
    DataRequired,
    Email,
    EqualTo,
    Length,
    Optional,
    ValidationError,
)

from kadi.api.models import AccessToken
from kadi.lib.conversion import strip
from kadi.lib.forms import ValidateDate
from kadi.modules.accounts.models import User, LocalIdentity
from kadi.modules.settings.models import MetadataTemplate

class EditProfileForm(FlaskForm):
    _constraints = LocalIdentity.Meta.constraints

    displayname = StringField(
        'Display name',
        filters=[strip],
        validators=[
            Length(max=_constraints['displayname']['length']['max']),
        ],
    )

    email = StringField(
        'Email',
        filters=[strip],
        validators=[
            DataRequired(),
            Email(),
            Length(max=_constraints['email']['length']['max']),
        ],
    )

    about = TextAreaField(
        'About',
        validators=[
            Length(max=User.Meta.constraints['about']['length']['max']),
        ],
    )

    image = FileField('Profile picture')

    remove_image = BooleanField('Remove current profile picture')

    submit = SubmitField('Save changes')

    def __init__(self, user, *args, **kwargs):
        data = {
            'displayname': user.identity.title,
            'email': user.identity.email,
            'about': user.about,
        }
        super().__init__(*args, data=data, **kwargs)

        if user.identity.type in ['ldap', 'shib']:
            description = 'Automatically set based on your user account.'

            self.displayname.render_kw = {'disabled': True}
            self.displayname.description = description
            self.email.render_kw = {'disabled': True}
            self.email.description = description

class NewTemplateForm(FlaskForm):
    _constraints = MetadataTemplate.Meta.constraints

    name = StringField(
        'Name',
        filters=[strip],
        validators=[
            DataRequired(),
            Length(max=_constraints['name']['length']['max']),
        ],
    )

    submit = SubmitField('Create Template')

    change = SubmitField('Save changes')

class ChangePasswordForm(FlaskForm):
    password = PasswordField(
        'Current password',
        validators=[DataRequired()],
    )

    new_password = PasswordField(
        'New password',
        validators=[DataRequired(), Length(min=8)],
        description='Minimum 8 characters.',
    )

    new_password2 = PasswordField(
        'Repeat new password',
        validators=[
            DataRequired(),
            EqualTo('new_password', 'Passwords do not match.'),
        ],
    )

    submit = SubmitField('Save changes')

class NewAccessTokenForm(FlaskForm):
    _constraints = AccessToken.Meta.constraints

    name = StringField(
        'Name',
        filters=[strip],
        validators=[
            DataRequired(),
            Length(max=_constraints['name']['length']['max']),
        ],
    )

    expires_at = StringField(
        'Expires at',
        validators=[Optional(), ValidateDate(fmt='%B %d, %Y')],
    )

    submit = SubmitField('Create Token')

    def validate_expires_at(self, expires_at):
        if expires_at.data is not None:
            expires_at = datetime.strptime(expires_at.data, '%B %d, %Y')
            if expires_at < datetime.utcnow():
                raise ValidationError('Date must be in the future.')
