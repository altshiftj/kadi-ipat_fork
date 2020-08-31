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
from wtforms import BooleanField
from wtforms import FileField
from wtforms import SelectField
from wtforms import StringField
from wtforms import SubmitField
from wtforms.validators import DataRequired
from wtforms.validators import Length

from .models import Group
from kadi.lib.conversion import lower
from kadi.lib.conversion import normalize
from kadi.lib.conversion import strip
from kadi.lib.forms import check_duplicate_identifier
from kadi.lib.forms import DynamicMultiSelectField
from kadi.lib.forms import KadiForm
from kadi.lib.forms import LFTextAreaField
from kadi.lib.forms import validate_identifier


class BaseGroupForm(KadiForm):
    """Base form class for use in creating or updating groups."""

    title = StringField(
        "Title",
        filters=[strip, normalize],
        validators=[
            DataRequired(),
            Length(max=Group.Meta.check_constraints["title"]["length"]["max"]),
        ],
    )

    identifier = StringField(
        "Identifier",
        filters=[lower, strip],
        validators=[
            DataRequired(),
            Length(max=Group.Meta.check_constraints["identifier"]["length"]["max"]),
            validate_identifier,
        ],
        description="Unique identifier of this group.",
    )

    description = LFTextAreaField(
        "Description",
        validators=[
            Length(max=Group.Meta.check_constraints["description"]["length"]["max"])
        ],
    )

    visibility = SelectField(
        "Visibility",
        choices=[
            (v, v.capitalize())
            for v in Group.Meta.check_constraints["visibility"]["values"]
        ],
        description=(
            "Public visibility makes the content of this group visible to every logged"
            " in user."
        ),
    )

    image = FileField("Image")


class NewGroupForm(BaseGroupForm):
    """A form for use in creating new groups."""

    submit = SubmitField("Create group")

    def validate_identifier(self, identifier):
        # pylint: disable=missing-function-docstring
        check_duplicate_identifier(identifier, Group)


class EditGroupForm(BaseGroupForm):
    """A form for use in editing existing groups.

    :param group: The group to edit, used for prefilling the form.
    """

    remove_image = BooleanField("Remove current image")

    submit = SubmitField("Save changes")

    def __init__(self, group, *args, **kwargs):
        self.group = group
        super().__init__(*args, obj=group, **kwargs)

    def validate_identifier(self, identifier):
        # pylint: disable=missing-function-docstring
        check_duplicate_identifier(identifier, Group, exclude=self.group)


class LinkResourcesForm(KadiForm):
    """A form for use in linking groups with records or collections."""

    records = DynamicMultiSelectField("Records", coerce=int)

    collections = DynamicMultiSelectField("Collections", coerce=int)

    submit = SubmitField("Link resources")

    def validate(self, extra_validators=None):
        success = super().validate(extra_validators=extra_validators)

        if success and (self.records.data or self.collections.data):
            return True

        return False


class AddMembersForm(KadiForm):
    """A form for use in adding members (i.e. user roles) to a group."""

    users = DynamicMultiSelectField("Users", coerce=int)

    role = SelectField(
        "Role",
        choices=[(r, r.capitalize()) for r, _ in Group.Meta.permissions["roles"]],
    )

    submit = SubmitField("Add members")

    def validate(self, extra_validators=None):
        success = super().validate(extra_validators=extra_validators)

        if success and self.users.data:
            return True

        return False
