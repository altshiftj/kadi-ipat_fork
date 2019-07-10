from uuid import uuid4

from sqlalchemy import UniqueConstraint
from sqlalchemy.dialects.postgresql import JSONB, UUID

from kadi.ext.db import db
from kadi.lib.db import generate_constraints
from kadi.lib.mixins import SearchableMixin, SimpleReprMixin, TimestampMixin

class Record(SimpleReprMixin, SearchableMixin, TimestampMixin, db.Model):

    class Meta():
        representation = ['id', 'user_id', 'identifier', 'state', 'visibility']

        searchable = ['identifier', 'title', 'description', 'extras']

        constraints = {
            'identifier': {'length': {'max': 50}},
            'title': {'length': {'max': 150}},
            'description': {'length': {'max': 1000}},
            'state': {
                'length': {'max': 50},
                'values': ['active', 'deleted']
            },
            'visibility': {
                'length': {'max': 50},
                'values': ['private', 'public']
            },
        }

        actions = [
            ('read', 'View this record and its files.'),
            ('update', 'Edit this record and its files.'),
            ('delete', 'Delete this record.'),
            ('permissions', 'Manage permissions for this record.'),
            ('link', 'Link this record with other objects.'),
        ]

        inherited_actions = [
            ('read', [('collections', 'read'), ('groups', 'read')]),
            ('update', [('collections', 'update')]),
            ('delete', [('collections', 'delete')]),
            ('permissions', [('collections', 'permissions')]),
            ('link', [('collections', 'link')]),
        ]


        default_permissions = {
            'read': {'visibility': 'public'},
        }

        roles = [
            ('member', ['read']),
            ('editor', ['read', 'update']),
            ('admin', ['read', 'update', 'delete', 'permissions', 'link']),
        ]

        global_actions = [
            ('create', 'Create records.'),
            ('read', 'View any record and its files.'),
            ('update', 'Edit any record and its files.'),
            ('delete', 'Delete any record.'),
            ('permissions', 'Manage permissions for any record.'),
            ('link', 'Link any record with other objects.'),
        ]

    __tablename__ = 'record'
    __table_args__ = (
        generate_constraints(Meta.constraints)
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

    identifier = db.Column(
        db.Text,
        index=True,
        unique=True,
        nullable=False,
    )

    title = db.Column(
        db.Text,
        nullable=False,
    )

    description = db.Column(
        db.Text,
        default='',
        nullable=False,
    )

    extras = db.Column(
        JSONB,
        default={},
        nullable=False,
    )

    state = db.Column(
        db.Text,
        default='active',
        index=True,
        nullable=False,
    )

    visibility = db.Column(
        db.Text,
        default='private',
        index=True,
        nullable=False,
    )

    files = db.relationship(
        'File',
        lazy='dynamic',
    )

    collections = db.relationship(
        'Collection',
        secondary='record_collection',
        lazy='dynamic',
    )

    groups = db.relationship(
        'Group',
        secondary='group_record',
        lazy='dynamic',
    )

    creator = db.relationship('User')

    @property
    def active_files(self):
        return self.files.active()

class File(SimpleReprMixin, TimestampMixin, db.Model):

    class Meta():
        representation = ['id', 'record_id', 'user_id', 'name', 'size',
                          'mimetype', 'chunk_count', 'state']

        constraints = {
            'name': {'length': {'max': 256}},
            'mimetype': {'length': {'max': 256}},
            'description': {'length': {'max': 1000}},
            'state': {
                'length': {'max': 50},
                'values': ['uploading', 'active', 'temporary', 'inactive',
                           'deleted']
            },
        }

    __tablename__ = 'file'
    __table_args__ = (
        generate_constraints(Meta.constraints)
    )

    id = db.Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid4,
    )

    record_id = db.Column(
        db.Integer,
        db.ForeignKey('record.id'),
        nullable=False,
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

    size = db.Column(
        db.BigInteger,
        nullable=False,
    )

    mimetype = db.Column(
        db.Text,
        default='application/octet-stream',
        nullable=False,
    )

    chunk_count = db.Column(
        db.Integer,
        nullable=False,
    )

    description = db.Column(
        db.Text,
        default='',
        nullable=False,
    )

    state = db.Column(
        db.Text,
        index=True,
        nullable=False,
    )

    chunks = db.relationship(
        'Chunk',
        lazy='dynamic',
    )

    record = db.relationship('Record')

    creator = db.relationship('User')

class Chunk(SimpleReprMixin, db.Model):

    class Meta():
        representation = ['id', 'file_id', 'index']

    __tablename__ = 'chunk'
    __table_args__ = (
        UniqueConstraint('file_id', 'index', name='uix_chunk_file_id_index'),
    )

    id = db.Column(
        db.Integer,
        primary_key=True,
    )

    file_id = db.Column(
        UUID(as_uuid=True),
        db.ForeignKey('file.id'),
        nullable=False,
    )

    index = db.Column(
        db.Integer,
        nullable=False,
    )

    file = db.relationship('File')

record_collection = db.Table('record_collection',
    db.Column(
        'record_id',
        db.Integer,
        db.ForeignKey('record.id'),
        primary_key=True,
    ),
    db.Column(
        'collection_id',
        db.Integer,
        db.ForeignKey('collection.id'),
        primary_key=True,
    ),
)
