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


from flask import current_app
from flask_wtf import FlaskForm
from wtforms import (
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

from kadi.lib.conversion import lower, normalize, strip
from kadi.lib.forms import validate_username as _validate_username

from .models import LocalIdentity
from .providers.shib import ShibProvider


def get_login_form(provider):
    """Get a login form based on a given authentication provider.

    All fields and labels will have the given provider's type appended to their
    IDs in the form of ``<field_id>_<provider>``, so rendering multiple forms
    on a single page does not lead to issues because of duplicate IDs.

    :param provider: An authentication provider as specificed in
        ``AUTH_PROVIDER_TYPES`` in the application's configuration.
    :return: The login form.
    """
    form = None
    auth_providers = current_app.config['AUTH_PROVIDERS']

    if provider in auth_providers:
        form = auth_providers[provider]['form_class']()

        # Save the provider on the form so it can be easily referenced in a
        # template.
        form._provider = provider

        for field in form._fields.values():
            # Prevent duplicate ids.
            field.id = '{}_{}'.format(field.id, provider)
            field.label.field_id = field.id

    return form


class CredentialsLoginForm(FlaskForm):
    """A general login form using a username and a password."""

    username = StringField(
        'Username',
        filters=[lower, strip],
        validators=[DataRequired()],
    )

    password = PasswordField(
        'Password',
        validators=[DataRequired()],
    )

    submit = SubmitField('Login')


class ShibLoginForm(FlaskForm):
    """A login form for use in Shibboleth.

    The form uses a selection field which has to be populated with the entity
    IDs and display names of all valid identity providers.
    """

    idp = SelectField(
        'Institution',
        choices=[],
        validators=[DataRequired()],
    )

    submit = SubmitField('Login')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.idp.choices = ShibProvider.get_choices()


class RegistrationForm(FlaskForm):
    """A form for use in registering new local users."""

    username = StringField(
        'Username',
        filters=[lower, strip],
        validators=[
            DataRequired(),
            Length(
                min=LocalIdentity.Meta.constraints
                    ['username']['length']['min'],
                max=LocalIdentity.Meta.constraints
                    ['username']['length']['max'],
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
            DataRequired(),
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
        # pylint: disable=missing-function-docstring
        identity = LocalIdentity.query \
            .filter_by(username=username.data) \
            .first()

        if identity is not None:
            raise ValidationError('Username is already in use.')


class EmailConfirmationForm(FlaskForm):
    """A form for use in mandatory email confirmation for local users.

    Offers an optional email field to let a user change their current email
    address.
    """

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


class RequestPasswordResetForm(FlaskForm):
    """A form for use in requesting a password reset for local users."""

    username = StringField(
        'Username',
        filters=[lower, strip],
        validators=[DataRequired()],
    )

    submit = SubmitField('Submit request')


class ResetPasswordForm(FlaskForm):
    """A form for use in changing a local user's password."""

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
