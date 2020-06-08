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
from flask_wtf import FlaskForm
from wtforms import StringField
from wtforms import SubmitField
from wtforms.validators import DataRequired
from wtforms.validators import Length

from .models import MetadataTemplate
from kadi.lib.conversion import normalize
from kadi.lib.conversion import strip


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
