import os
from datetime import datetime
from hashlib import sha256

from sqlalchemy.dialects.postgresql import JSONB

from kadi.ext.db import db
from kadi.lib.db import generate_constraints, TimestampMixin
from kadi.lib.utils import SimpleReprMixin

class AccessToken(SimpleReprMixin, db.Model):

    class Meta:
        representation = ['id', 'user_id', 'name']

        constraints = {
            'name': {'length': {'max': 150}},
        }

    __tablename__ = 'access_token'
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

    token_hash = db.Column(
        db.Text,
        nullable=True,
        index=True,
    )

    created_at = db.Column(
        db.DateTime,
        default=datetime.utcnow,
        nullable=False,
    )

    expires_at = db.Column(
        db.DateTime,
        nullable=True,
    )

    user = db.relationship(
        'User',
        back_populates='access_tokens',
    )

    @staticmethod
    def hash_token(token):
        if isinstance(token, str):
            token = token.encode()
        return sha256(token).hexdigest()

    @staticmethod
    def new_token(num_bytes=24):
        return os.urandom(num_bytes).hex()

    @classmethod
    def filter_by_token(cls, token):
        token_hash = cls.hash_token(token)
        return cls.query.filter_by(token_hash=token_hash)

    @classmethod
    def create(cls, user=None, name=None, expires_at=None, token=None):
        access_token = cls(
            user=user,
            name=name,
            expires_at=expires_at,
        )

        token = token if token is not None else cls.new_token()
        access_token.set_token(token)

        db.session.add(access_token)
        return access_token

    @property
    def is_expired(self):
        if self.expires_at:
            return self.expires_at < datetime.utcnow()
        return False

    def set_token(self, token):
        self.token_hash = self.hash_token(token)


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
