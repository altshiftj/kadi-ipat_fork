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


from kadi.ext.db import db
from kadi.lib.db import generate_constraints, TimestampMixin
from kadi.lib.utils import SimpleReprMixin

from kadi.modules.records.extras import ExtrasJSONB


class MetadataTemplate(SimpleReprMixin, TimestampMixin, db.Model):
    """Model to represent templates for extra record metadata."""

    class Meta:
        """Container to store meta class attributes."""

        representation = ['id', 'user_id', 'name']
        """See :class:`.SimpleReprMixin`."""

        constraints = {
            'name': {'length': {'max': 150}},
        }
        """See :func:`kadi.lib.db.generate_constraints`."""

    __tablename__ = 'metadata_template'
    __table_args__ = generate_constraints(Meta.constraints)

    id = db.Column(
        db.Integer,
        primary_key=True,
    )
    """The ID of the template, auto incremented."""

    user_id = db.Column(
        db.Integer,
        db.ForeignKey('user.id'),
        nullable=False,
    )
    """The ID of the user that created the template."""

    name = db.Column(
        db.Text,
        nullable=False,
    )
    """The name of the template.

    Restricted to a maximum length of 150 characters.
    """

    data = db.Column(
        ExtrasJSONB,
        nullable=False,
    )
    """The data of the template.

    See :attr:`.Record.extras`.
    """

    creator = db.relationship(
        'User',
        back_populates='metadata_templates',
    )

    @classmethod
    def create(cls, *, creator, name, data=None):
        """Create a new metadata template and add it to the database session.

        :param creator: The user that created the template.
        :param name: The name of the template.
        :param data: (optional) The data the template should contain.
        :return: The new MetadataTemplate object.
        """
        data = data if data is not None else []

        template = cls(
            creator=creator,
            name=name,
            data=data,
        )

        db.session.add(template)
        return template
