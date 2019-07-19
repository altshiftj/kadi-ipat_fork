from datetime import datetime

from sqlalchemy.dialects.postgresql import JSONB

from kadi.ext.db import db
from kadi.lib.db import composite_index, generate_constraints
from kadi.lib.mixins import SimpleReprMixin

class Notification(SimpleReprMixin, db.Model):

    class Meta():
        representation = ['id', 'user_id', 'name']

        constraints = {
            'name': {'length': {'max': 256}},
        }

    __tablename__ = 'notification'
    __table_args__ = (
        generate_constraints(Meta.constraints) + (
            composite_index('user_id', 'name'),
        )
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

    user = db.relationship('User')

    @classmethod
    def create(cls, user=None, name=None, data=None):
        notification = cls(
            user=user,
            name=name,
            data=data,
        )

        db.session.add(notification)
        return notification
