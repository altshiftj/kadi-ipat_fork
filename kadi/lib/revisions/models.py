from datetime import datetime

from kadi.ext.db import db
from kadi.lib.db import generate_constraints
from kadi.lib.utils import SimpleReprMixin


class Revision(SimpleReprMixin, db.Model):
    """Model to represent general revision metadata.

    The specific revision models linked to this model are created dynamically
    instead, based on the columns of the models to store revisions of. See
    :func:`kadi.lib.revisions.core.setup_revisions`.
    """

    class Meta:
        """Container to store meta class attributes."""

        representation = ['id', 'timestamp', 'user_id', 'transaction_type']
        """See :class:`kadi.lib.utils.SimpleReprMixin`."""

        constraints = {
            'transaction_type': {'values': ['create', 'update', 'delete']},
        }
        """See :func:`kadi.lib.db.generate_constraints`."""

    __tablename__ = 'revision'
    __table_args__ = generate_constraints(Meta.constraints)


    id = db.Column(
        db.Integer,
        primary_key=True,
    )
    """The ID of the revision, auto incremented."""

    timestamp = db.Column(
        db.DateTime,
        default=datetime.utcnow,
        nullable=False,
    )
    """The timestamp of the revision."""

    transaction_type = db.Column(
        db.Text,
        nullable=False,
    )
    """The transaction type of the revision.

    One of ``'create'``, ``'update'`` or ``'delete'``.
    """

    user_id = db.Column(
        db.Integer,
        db.ForeignKey('user.id'),
        nullable=False,
    )
    """The ID of the user that triggered the revision."""

    user = db.relationship(
        'User',
        back_populates='revisions',
    )

    @classmethod
    def create(cls, *, user, transaction_type):
        """Create a new revision and add it to the database session.

        :param user: The user that triggered the revision.
        :param transaction_type: The transaction type of the revision.
        :return: New Revision object.
        """

        # Use the user_id directly, as otherwise SQLAlchemy will emit warnings
        # when using the user relationship inside the flush-event used for
        # automatic revision creation.
        revision = cls(user_id=user.id, transaction_type=transaction_type)
        db.session.add(revision)
        return revision
