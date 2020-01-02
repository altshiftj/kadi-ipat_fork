from datetime import datetime

from sqlalchemy.dialects.postgresql import JSONB

from kadi.ext.db import db
from kadi.lib.db import composite_index
from kadi.lib.utils import SimpleReprMixin


class Notification(SimpleReprMixin, db.Model):
    """Model to represent user notifications."""

    class Meta:
        """Container to store meta class attributes."""

        representation = ['id', 'user_id', 'name']
        """See :class:`kadi.lib.utils.SimpleReprMixin`."""

    __tablename__ = 'notification'
    __table_args__ = (
        composite_index('user_id', 'name'),
    )

    id = db.Column(
        db.Integer,
        primary_key=True,
    )
    """The ID of the notification, auto incremented."""

    user_id = db.Column(
        db.Integer,
        db.ForeignKey('user.id'),
        nullable=False,
    )
    """The ID of the user that should receive the notification."""

    name = db.Column(
        db.Text,
        nullable=False,
    )
    """The name/type of notification."""

    data = db.Column(
        JSONB,
        nullable=True,
    )
    """The data of the notification, depending on it's type."""

    created_at = db.Column(
        db.DateTime,
        default=datetime.utcnow,
        nullable=False,
    )
    """The date and time the notification was created at."""

    user = db.relationship(
        'User',
        back_populates='notifications',
    )

    @classmethod
    def create(cls, *, user, name, data):
        """Create a new metadata template and add it to the database session.

        :param user: The user that should receive the notification.
        :param name: The name/type of the notification.
        :param data: The data of the notification.
        :return: New Notification object.
        """
        notification = cls(
            user=user,
            name=name,
            data=data,
        )

        db.session.add(notification)
        return notification
