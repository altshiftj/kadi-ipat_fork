from sqlalchemy.dialects.postgresql import JSONB

from kadi.ext.db import db
from kadi.lib.db import generate_constraints, TimestampMixin
from kadi.lib.utils import SimpleReprMixin


class MetadataTemplate(SimpleReprMixin, TimestampMixin, db.Model):
    """Model to represent templates for extra record metadata."""

    class Meta:
        """Container to store meta class attributes."""

        representation = ['id', 'user_id', 'name']
        """See :class:`kadi.lib.utils.SimpleReprMixin`."""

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
        JSONB,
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
        :return: New MetadataTemplate object.
        """
        data = data if data is not None else []

        template = cls(
            creator=creator,
            name=name,
            data=data,
        )

        db.session.add(template)
        return template
