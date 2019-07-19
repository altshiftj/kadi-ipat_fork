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
from .util import get_provider_config
from kadi.ext.db import db
from kadi.lib.conversion import lower, strip
from kadi.lib.forms import validate_username as _validate_username

class CredentialsLoginForm(FlaskForm):
    identifier = StringField(
        'Identifier',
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

def get_login_form(provider):
    form = None
    if provider == 'local':
        form = CredentialsLoginForm()
        form.identifier.label.text = 'Username'
    elif provider == 'ldap':
        form = CredentialsLoginForm()
        form.identifier.label.text = 'Username or Email'
    elif provider == 'shib':
        form = ShibLoginForm()
        institutions = get_provider_config(provider).get('institutions', [])
        choices = [(id, institutions[id].get('title', id)) \
                   for id in institutions]
        choices.insert(0, ('', 'Please select your institution...'))
        form.institution.choices = choices
    return form

def get_login_forms(providers):
    forms = {}
    for provider in providers:
        forms[provider] = get_login_form(provider)
    return forms

def _validate_email(email, prev_email=None):
    identity = LocalIdentity.query.filter(
        db.func.lower(LocalIdentity.email) == db.func.lower(email),
        LocalIdentity.is_email_confirmed == True,
    ).first()
    if identity and (not prev_email or prev_email != identity.email):
        raise ValidationError('Email address is already in use.')

class RegistrationForm(FlaskForm):
    _constraints = LocalIdentity.Meta.constraints

    username = StringField(
        'Username',
        filters=[lower, strip],
        validators=[
            DataRequired(),
            Length(
                min=_constraints['username']['length']['min'],
                max=_constraints['username']['length']['max'],
            ),
            _validate_username,
        ],
        description='Allowed are alphanumeric characters with single hyphens' \
                    ' in between (minimum {} characters).'.format(
                        _constraints['username']['length']['min']),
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
        identity = LocalIdentity.query.filter_by(username=username.data).first()
        if identity is not None:
            raise ValidationError('Username is already in use.')

    def validate_email(self, email):
        _validate_email(email.data)

class ResendConfirmationEmailForm(FlaskForm):
    _constraints = LocalIdentity.Meta.constraints

    email = StringField(
        'Wrong email address? Enter your new address here:',
        filters=[strip],
        validators=[
            Optional(),
            Email(),
            Length(max=_constraints['email']['length']['max']),
        ],
    )

    submit = SubmitField('Resend')

    def __init__(self, *args, **kwargs):
        self.prev_email = kwargs.pop('prev_email', None)
        super().__init__(*args, **kwargs)

    def validate_email(self, email):
        _validate_email(email.data, prev_email=self.prev_email)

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
