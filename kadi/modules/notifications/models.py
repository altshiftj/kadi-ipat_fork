from datetime import datetime

from sqlalchemy.dialects.postgresql import JSONB

from kadi.ext.db import db
from kadi.lib.db.utils import composite_index
from kadi.lib.utils import SimpleReprMixin

class Notification(SimpleReprMixin, db.Model):

    class Meta():
        representation = ['id', 'user_id', 'name']

    __tablename__ = 'notification'
    __table_args__ = (
        composite_index('user_id', 'name'),
    )

    id = db.Column(
        db.Integer,
        primary_key=True,
    )

    user_id = db.Column(
        db.Integer,
        db.ForeignKey('user.id'),
        nullable=False,
    )

    name = db.Column(
        db.Text,
        nullable=False,
    )

    data = db.Column(
        JSONB,
        nullable=True,
    )

    created_at = db.Column(
        db.DateTime,
        default=datetime.utcnow,
        nullable=False,
    )

    user = db.relationship(
        'User',
        back_populates='notifications',
    )

    @classmethod
    def create(cls, user=None, name=None, data=None):
        notification = cls(
            user=user,
            name=name,
            data=data,
        )

        db.session.add(notification)
        return notification
