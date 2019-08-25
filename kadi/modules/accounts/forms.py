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
from kadi.ext.db import db
from kadi.lib.conversion import lower, strip
from kadi.lib.forms import validate_username as _validate_username

def _check_duplicate_email(email, prev_email=None):
    identity = LocalIdentity.query.filter(
        db.func.lower(LocalIdentity.email) == db.func.lower(email),
        LocalIdentity.is_email_confirmed == True,
    ).first()

    if identity and (not prev_email or prev_email != identity.email):
        raise ValidationError('Email address is already in use.')

def get_login_form(provider):
    form = None

    if provider in ['local', 'ldap']:
        form = CredentialsLoginForm()
    elif provider == 'shib':
        form = ShibLoginForm()
        form.institution.choices = ShibProvider.get_choices()

    if form:
        # Prevent duplicate ids.
        for name, field in form._fields.items():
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

    def validate_email(self, email):
        _check_duplicate_email(email.data)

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

    def validate_email(self, email):
        _check_duplicate_email(email.data, prev_email=self.prev_email)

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
