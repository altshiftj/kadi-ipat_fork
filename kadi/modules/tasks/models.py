from uuid import uuid4

from sqlalchemy.dialects.postgresql import JSONB, UUID

from kadi.ext.db import db
from kadi.lib.db.utils import (
    composite_index,
    generate_constraints,
    TimestampMixin,
)
from kadi.lib.utils import SimpleReprMixin

class Task(SimpleReprMixin, TimestampMixin, db.Model):

    class Meta():
        representation = ['id', 'user_id', 'name', 'state']

        constraints = {
            'name': {'length': {'max': 256}},
            'description': {'length': {'max': 100}},
            'state': {'values': ['pending', 'running', 'revoked', 'success',
                                 'failure']},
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
        nullable=True,
    )

    name = db.Column(
        db.Text,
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
    def create(cls, creator=None, name=None, state='pending'):
        task = cls(
            creator=creator,
            name=name,
            state=state,
        )

        db.session.add(task)
        return task

    @property
    def is_revoked(self):
        return self.state == 'revoked'

    def revoke(self):
        if self.state in ['pending', 'running']:
            self.state = 'revoked'

    def update_progress(self, percent):
        if not self.is_revoked:
            self.progress = int(percent)
