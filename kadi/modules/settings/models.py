from sqlalchemy.dialects.postgresql import JSONB

from kadi.ext.db import db
from kadi.lib.db import generate_constraints, TimestampMixin
from kadi.lib.utils import SimpleReprMixin


class MetadataTemplate(SimpleReprMixin, TimestampMixin, db.Model):
    class Meta:
        representation = ['id', 'user_id', 'name']

        constraints = {
            'name': {'length': {'max': 150}},
        }

    __tablename__ = 'metadata_template'
    __table_args__ = generate_constraints(Meta.constraints)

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
        default=lambda: [],
        nullable=False,
    )

    creator = db.relationship(
        'User',
        back_populates='metadata_templates',
    )

    @classmethod
    def create(cls, creator=None, name=None, data=None):
        data = data if data is not None else []

        template = cls(
            creator=creator,
            name=name,
            data=data,
        )

        db.session.add(template)
        return template
