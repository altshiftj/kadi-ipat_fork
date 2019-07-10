from datetime import datetime
from uuid import uuid4

from sqlalchemy.dialects.postgresql import JSONB, UUID

from kadi.ext.db import db
from kadi.lib.db import composite_index, generate_constraints
from kadi.lib.mixins import SimpleReprMixin, TimestampMixin

class Task(SimpleReprMixin, TimestampMixin, db.Model):

    class Meta():
        representation = ['id', 'user_id', 'name', 'state']

        constraints = {
            'name': {'length': {'max': 256}},
            'description': {'length': {'max': 100}},
            'state': {
                'length': {'max': 50},
                'values': ['pending', 'running', 'revoked', 'success',
                           'failure'],
            },
            'progress': {'range': {'min': 0, 'max': 100}},
        }

    __tablename__ = 'task'
    __table_args__ = (
        generate_constraints(Meta.constraints) + (
            composite_index('user_id', 'name', 'state'),
        )
    )

    id = db.Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid4,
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

    description = db.Column(
        db.Text,
        default='',
        nullable=False,
    )

    state = db.Column(
        db.Text,
        default='pending',
        index=True,
        nullable=False,
    )

    progress = db.Column(
        db.Integer,
        default=0,
        nullable=False,
    )

    result = db.Column(
        JSONB,
        nullable=True,
    )

    creator = db.relationship('User')
