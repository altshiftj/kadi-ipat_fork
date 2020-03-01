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


from sqlalchemy.exc import IntegrityError

from kadi.ext.db import db
from kadi.lib.db import generate_constraints
from kadi.lib.utils import SimpleReprMixin


class Tag(SimpleReprMixin, db.Model):
    """Model to represent object tags."""

    class Meta:
        """Container to store meta class attributes."""

        representation = ['id', 'name']
        """See :class:`.SimpleReprMixin`."""

        constraints = {
            'name': {'length': {'max': 50}},
        }
        """See :func:`kadi.lib.db.generate_constraints`."""

    __tablename__ = 'tag'
    __table_args__ = generate_constraints(Meta.constraints)


    id = db.Column(
        db.Integer,
        primary_key=True,
    )
    """The ID of the tag, auto incremented."""

    name = db.Column(
        db.Text,
        index=True,
        unique=True,
        nullable=False,
    )
    """The unique name of the tag.

    Restricted to a maximum length of 50 characters.
    """

    records = db.relationship(
        'Record',
        secondary='record_tag',
        lazy='dynamic',
        back_populates='tags',
    )

    collections = db.relationship(
        'Collection',
        secondary='collection_tag',
        lazy='dynamic',
        back_populates='tags',
    )

    @classmethod
    def create(cls, *, name):
        """Create a new tag and add it to the database session.

        :param name: The name of the tag.
        :return: The new Tag object.
        """
        tag = cls(name=name)
        db.session.add(tag)
        return tag

    @classmethod
    def get_or_create(cls, name, check_integrity=True):
        """Return an existing tag or create one if it does not exist yet.

        :param name: The name of the tag.
        :param check_integrity: (optional) Check if a newly created tag does
            not collide with another one created at the same time. If
            ``False``, the caller should check for integrity errors instead.
        :return: New or existing Tag object.
        """
        tag_query = cls.query.filter_by(name=name)
        tag = tag_query.first()

        if not tag:
            tag = cls.create(name=name)

            if check_integrity:
                try:
                    db.session.flush()
                except IntegrityError:
                    db.session.rollback()
                    return tag_query.first()

        return tag

    @classmethod
    def tag_object(cls, obj, names):
        """Tag an object with one or multiple tags.

        The given object needs a ``tags`` relationship. Will create a new tag
        object for each tag name that does not yet exist in the database and
        remove tags from the given object that are not in the given list.

        :param obj: The object to tag.
        :param names: A list of tag names.
        """

        # Disable autoflush to not create unnecessary revisions for each tag in
        # case the object is revisioned.
        with db.session.no_autoflush:
            for tag in obj.tags:
                if tag.name not in names:
                    obj.tags.remove(tag)

            for name in names:
                # Let the caller handle integrity errors, as otherwhise a flush
                # is issued for each check (for the same reason as above).
                tag = cls.get_or_create(name, check_integrity=False)
                if tag not in obj.tags:
                    obj.tags.append(tag)
