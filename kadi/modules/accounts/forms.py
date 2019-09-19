from flask_wtf import FlaskForm
from wtforms import (
    BooleanField,
    PasswordField,
    SelectField,
    StringField,
    SubmitField,
)
from wtforms.validators import (
    DataRequired,
    Email,
    EqualTo,
    Length,
    Optional,
    ValidationError,
)

from .models import LocalIdentity
from .providers.shib import ShibProvider
from kadi.lib.conversion import lower, normalize, strip
from kadi.lib.forms import validate_username as _validate_username

def get_login_form(provider):
    form = None

    if provider in ['local', 'ldap']:
        form = CredentialsLoginForm()
    elif provider == 'shib':
        form = ShibLoginForm()
        form.institution.choices = ShibProvider.get_choices()

    if form:
        # Prevent duplicate ids.
        for field in form._fields.values():
            field.id = '{}_{}'.format(field.id, provider)
            field.label.field_id = field.id

    return form

class CredentialsLoginForm(FlaskForm):

    username = StringField(
        'Username',
        filters=[lower, strip],
        validators=[DataRequired()],
    )

    password = PasswordField(
        'Password',
        validators=[DataRequired()],
    )

    remember_me = BooleanField('Remember me')

    submit = SubmitField('Login')

class ShibLoginForm(FlaskForm):

    institution = SelectField(
        'Institution',
        choices=[],
        validators=[DataRequired()],
    )

    submit = SubmitField('Login')

class RegistrationForm(FlaskForm):

    username = StringField(
        'Username',
        filters=[lower, strip],
        validators=[
            DataRequired(),
            Length(
                min=LocalIdentity.Meta.constraints['username']['length']['min'],
                max=LocalIdentity.Meta.constraints['username']['length']['max'],
            ),
            _validate_username,
        ],
        description=('Allowed are alphanumeric characters with single hyphens'
                     ' in between (minimum {} characters).'
                     .format(LocalIdentity.Meta.constraints
                            ['username']['length']['min'])),
    )

    displayname = StringField(
        'Display name',
        filters=[strip, normalize],
        validators=[
            Length(max=LocalIdentity.Meta.constraints
                       ['displayname']['length']['max']),
        ],
    )

    email = StringField(
        'Email',
        filters=[strip],
        validators=[
            DataRequired(),
            Email(),
            Length(max=LocalIdentity.Meta.constraints
                       ['email']['length']['max']),
        ],
    )

    password = PasswordField(
        'Password',
        validators=[DataRequired(), Length(min=8)],
        description='Minimum 8 characters.',
    )

    password2 = PasswordField(
        'Repeat password',
        validators=[
            DataRequired(),
            EqualTo('password', 'Passwords do not match.'),
        ],
    )

    submit = SubmitField('Register')

    def validate_username(self, username):
        identity = LocalIdentity.query \
            .filter_by(username=username.data) \
            .first()
        if identity is not None:
            raise ValidationError('Username is already in use.')

class ResendConfirmationEmailForm(FlaskForm):

    email = StringField(
        'Wrong email address? Enter your new address here:',
        filters=[strip],
        validators=[
            Optional(),
            Email(),
            Length(max=LocalIdentity.Meta.constraints
                       ['email']['length']['max']),
        ],
    )

    submit = SubmitField('Resend')

    def __init__(self, *args, prev_email=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.prev_email = prev_email

class RequestPasswordResetForm(FlaskForm):

    username = StringField(
        'Username',
        filters=[lower, strip],
        validators=[DataRequired()],
    )

    submit = SubmitField('Submit request')

class ResetPasswordForm(FlaskForm):

    password = PasswordField(
        'Password',
        validators=[DataRequired(), Length(min=8)],
        description='Minimum 8 characters.',
    )

    password2 = PasswordField(
        'Repeat password',
        validators=[
            DataRequired(),
            EqualTo('password', 'Passwords do not match.'),
        ],
    )

    submit = SubmitField('Save new password')
