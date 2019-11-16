from datetime import datetime

from kadi.ext.db import db
from kadi.lib.db import generate_constraints
from kadi.lib.utils import SimpleReprMixin


class Revision(SimpleReprMixin, db.Model):
    class Meta:
        representation = ['id', 'timestamp', 'user_id', 'transaction_type']

        constraints = {
            'transaction_type': {'values': ['create', 'update', 'delete']},
        }

    __tablename__ = 'revision'
    __table_args__ = generate_constraints(Meta.constraints)


    id = db.Column(
        db.Integer,
        primary_key=True,
    )

    timestamp = db.Column(
        db.DateTime,
        default=datetime.utcnow,
        nullable=False,
    )

    transaction_type = db.Column(
        db.Text,
        nullable=False,
    )

    user_id = db.Column(
        db.Integer,
        db.ForeignKey('user.id'),
        nullable=False,
    )

    user = db.relationship(
        'User',
        back_populates='revisions',
    )

    @classmethod
    def create(cls, user=None, transaction_type=None):
        # Use the user_id directly, as otherwise SQLAlchemy will emit warnings
        # when using the relationship inside the flush-event for automatic
        # revision creation.
        revision = cls(user_id=user.id, transaction_type=transaction_type)
        db.session.add(revision)
        return revision
