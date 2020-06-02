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
from wtforms import BooleanField
from wtforms import FileField
from wtforms import PasswordField
from wtforms import StringField
from wtforms import SubmitField
from wtforms.validators import DataRequired
from wtforms.validators import Email
from wtforms.validators import EqualTo
from wtforms.validators import Length
from wtforms.validators import Optional

from kadi.lib.api.models import AccessToken
from kadi.lib.conversion import normalize
from kadi.lib.conversion import strip
from kadi.lib.forms import LFTextAreaField
from kadi.lib.forms import UTCDateTimeField
from kadi.modules.accounts.models import LocalIdentity
from kadi.modules.accounts.models import User
from kadi.modules.settings.models import MetadataTemplate


class EditProfileForm(FlaskForm):
    """A form for use in editing a user's profile information.

    :param user: The user to prepopulate the fields with.
    """

    displayname = StringField(
        "Display name", filters=[strip, normalize], validators=[DataRequired()]
    )

    email = StringField(
        "Email",
        filters=[strip],
        validators=[
            DataRequired(),
            Email(),
            Length(max=LocalIdentity.Meta.check_constraints["email"]["length"]["max"]),
        ],
    )

    show_email = BooleanField("Show email address on profile")

    about = LFTextAreaField(
        "About",
        validators=[Length(max=User.Meta.check_constraints["about"]["length"]["max"])],
    )

    image = FileField("Profile picture")

    remove_image = BooleanField("Remove current profile picture")

    submit = SubmitField("Save changes")

    def __init__(self, user, *args, **kwargs):
        # Prepopulate using the user data if the form was not submitted.
        data = {
            "displayname": user.identity.displayname,
            "email": user.identity.email,
            "show_email": not user.email_is_private,
            "about": user.about,
        }

        super().__init__(*args, data=data, **kwargs)

        if user.identity.type != "local":
            description = (
                "Automatically set based on your"
                f" {user.identity.Meta.identity_type['name']} account."
            )
            self.email.description = description

        identity_class = current_app.config["AUTH_PROVIDERS"][user.identity.type][
            "identity_class"
        ]
        validator = Length(
            max=identity_class.Meta.check_constraints["displayname"]["length"]["max"]
        )
        self.displayname.validators.append(validator)


class ManageTemplateForm(FlaskForm):
    """A form for use in creating new extra record metadata templates."""

    name = StringField(
        "Name",
        filters=[strip, normalize],
        validators=[
            DataRequired(),
            Length(
                max=MetadataTemplate.Meta.check_constraints["name"]["length"]["max"]
            ),
        ],
    )

    submit_create = SubmitField("Create template")

    submit_update = SubmitField("Save changes")


class ChangePasswordForm(FlaskForm):
    """A form for use in changing a local user's password."""

    password = PasswordField("Current password", validators=[DataRequired()])

    new_password = PasswordField(
        "New password", validators=[DataRequired(), Length(min=8)]
    )

    new_password2 = PasswordField(
        "Repeat new password",
        validators=[
            DataRequired(),
            EqualTo("new_password", "Passwords do not match."),
        ],
    )

    submit = SubmitField("Save changes")


class NewAccessTokenForm(FlaskForm):
    """A form for use in creating new acces tokens."""

    name = StringField(
        "Name",
        filters=[strip, normalize],
        validators=[
            DataRequired(),
            Length(max=AccessToken.Meta.check_constraints["name"]["length"]["max"]),
        ],
    )

    expires_at = UTCDateTimeField("Expires at", validators=[Optional()])

    submit = SubmitField("Create token")
