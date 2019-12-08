from uuid import uuid4

from sqlalchemy.dialects.postgresql import JSONB, UUID

from kadi.ext.db import db
from kadi.lib.db import (
    composite_index,
    generate_constraints,
    TimestampMixin,
)
from kadi.lib.utils import SimpleReprMixin


class Task(SimpleReprMixin, TimestampMixin, db.Model):
    class Meta:
        representation = ['id', 'user_id', 'name', 'state']

        constraints = {
            'name': {'length': {'max': 256}},
            'state': {'values': ['pending', 'running', 'revoked', 'success',
                                 'failure']},
            'progress': {'range': {'min': 0, 'max': 100}},
        }

    __tablename__ = 'task'
    __table_args__ = generate_constraints(Meta.constraints) + (
        composite_index('user_id', 'name', 'state'),
    )

    id = db.Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid4,
    )

    user_id = db.Column(
        db.Integer,
        db.ForeignKey('user.id'),
        nullable=True,
    )

    name = db.Column(
        db.Text,
        nullable=False,
    )

    arguments = db.Column(
        JSONB,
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

    creator = db.relationship(
        'User',
        back_populates='tasks',
    )

    @classmethod
    def create(cls, creator=None, name=None, args_list=None, kwargs=None,
               state='pending'):
        arguments = {
            'args': args_list if args_list is not None else [],
            'kwargs': kwargs if kwargs is not None else {},
        }

        task = cls(
            creator=creator,
            name=name,
            arguments=arguments,
            state=state,
        )

        db.session.add(task)
        return task

    @property
    def is_revoked(self):
        # Refresh the object to always get up to date values, as revoking might
        # happen outside the current session context.
        db.session.refresh(self)
        return self.state == 'revoked'

    def revoke(self):
        if self.state in ['pending', 'running']:
            self.state = 'revoked'
            db.session.commit()

    def update_progress(self, percent):
        if not self.is_revoked and 0 <= percent <= 100:
            self.progress = int(percent)
            db.session.commit()
