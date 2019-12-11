import math
from datetime import datetime
from mimetypes import guess_type
from uuid import uuid4

from flask import current_app
from sqlalchemy import UniqueConstraint
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.exc import IntegrityError

from kadi.ext.db import db
from kadi.lib.db import generate_constraints, TimestampMixin
from kadi.lib.search.core import SearchableMixin
from kadi.lib.utils import find_dict_in_list, SimpleReprMixin


class Record(SimpleReprMixin, SearchableMixin, TimestampMixin, db.Model):
    class Meta:
        representation = ['id', 'user_id', 'identifier', 'state', 'visibility']

        search_index = ['identifier', 'title', 'plain_description', 'extras',
                        'created_at', 'last_modified']

        revision = ['identifier', 'title', 'description', 'extras', 'state',
                    'visibility', 'tags[name]']

        permissions = {
            'actions': [
                ('read', 'View this record and its files.'),
                ('update', 'Edit this record and its files.'),
                ('delete', 'Delete this record.'),
                ('permissions', 'Manage permissions for this record.'),
                ('link', 'Link this record with other objects.'),
            ],
            'default_permissions': {
                'read': {'visibility': 'public'},
            },
            'roles': [
                ('member', ['read']),
                ('editor', ['read', 'update', 'link']),
                ('admin', ['read', 'update', 'link', 'permissions', 'delete']),
            ],
            'global_actions': [
                ('create', 'Create records.'),
                ('read', 'View any record and its files.'),
                ('update', 'Edit any record and its files.'),
                ('delete', 'Delete any record.'),
                ('permissions', 'Manage permissions for any record.'),
                ('link', 'Link any record with other objects.'),
            ]
        }

        constraints = {
            'identifier': {'length': {'max': 50}},
            'title': {'length': {'max': 150}},
            'description': {'length': {'max': 10000}},
            'state': {'values': ['active', 'deleted']},
            'visibility': {'values': ['private', 'public']},
        }

    __tablename__ = 'record'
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

    plain_description = db.Column(
        db.Text,
        default='',
        nullable=False,
    )

    extras = db.Column(
        JSONB,
        default=lambda: [],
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
        back_populates='record',
    )

    collections = db.relationship(
        'Collection',
        secondary='record_collection',
        lazy='dynamic',
        back_populates='records',
    )

    groups = db.relationship(
        'Group',
        secondary='group_record',
        lazy='dynamic',
        back_populates='records',
    )

    creator = db.relationship(
        'User',
        back_populates='records',
    )

    tags = db.relationship(
        'Tag',
        secondary='record_tag',
        lazy='dynamic',
        back_populates='records',
    )

    links_to = db.relationship(
        'RecordLink',
        lazy='dynamic',
        back_populates='record_from',
        foreign_keys='RecordLink.record_from_id'
    )

    linked_from = db.relationship(
        'RecordLink',
        lazy='dynamic',
        back_populates='record_to',
        foreign_keys='RecordLink.record_to_id'
    )

    @classmethod
    def create(cls, creator=None, identifier=None, title=None, description='',
               plain_description='', extras=None, state='active',
               visibility='private'):
        extras = extras if extras is not None else []

        record = cls(
            creator=creator,
            identifier=identifier,
            title=title,
            description=description,
            plain_description=plain_description,
            extras=extras,
            state=state,
            visibility=visibility,
        )

        db.session.add(record)
        return record

    @property
    def active_files(self):
        return self.files.active()

    def get_files(self):
        return self.active_files.all()

    def delete(self):
        self.state = 'deleted'

    def restore(self):
        self.state = 'active'

    def get_extra(self, key):
        return find_dict_in_list(self.extras, 'key', key)


class File(SimpleReprMixin, TimestampMixin, db.Model):
    class Meta:
        representation = ['id', 'record_id', 'user_id', 'name', 'size',
                          'mimetype', 'chunk_count', 'state']

        revision = ['name', 'mimetype', 'description', 'state']

        constraints = {
            'name': {'length': {'max': 256}},
            'size': {'range': {'min': 0}},
            'chunk_count': {'range': {'min': 0}},
            'mimetype': {'length': {'max': 256}},
            'description': {'length': {'max': 10000}},
            'state': {'values': ['uploading', 'processing', 'active',
                                 'temporary', 'inactive', 'deleted']},
            'checksum': {'length': {'max': 256}},
            'storage_type': {'values': ['local']},
        }

    __tablename__ = 'file'
    __table_args__ = generate_constraints(Meta.constraints)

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
        nullable=False,
    )
    """User provided mimetype.

    Uses the file extension if not provided or magic_mimetype as fallback.
    """

    magic_mimetype = db.Column(
        db.Text,
        nullable=False,
    )
    """Mimetype based on magic numbers in a file's content."""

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

    checksum = db.Column(
        db.Text,
        nullable=True,
    )

    storage_type = db.Column(
        db.Text,
        default='local',
        nullable=False,
    )

    chunks = db.relationship(
        'Chunk',
        lazy='dynamic',
        back_populates='file',
    )

    record = db.relationship(
        'Record',
        back_populates='files',
    )

    creator = db.relationship(
        'User',
        back_populates='files',
    )

    @classmethod
    def create(cls, id=None, record=None, creator=None, name=None, size=None,
               state=None, checksum=None, chunk_count=None, mimetype=None,
               magic_mimetype=None, description='', storage_type='local'):

        if chunk_count is None:
            chunksize = current_app.config['FILE_CHUNKSIZE']
            chunk_count = math.ceil(size / chunksize) if size > 0 else 1

        mimetype = mimetype if mimetype is not None else guess_type(name)[0]
        if mimetype is None:
            mimetype = 'application/octet-stream'

        magic_mimetype = (magic_mimetype if magic_mimetype is not None else
                          mimetype)

        file = cls(
            record=record,
            creator=creator,
            name=name,
            size=size,
            chunk_count=chunk_count,
            mimetype=mimetype,
            magic_mimetype=magic_mimetype,
            description=description,
            state=state,
            checksum=checksum,
            storage_type=storage_type,
        )

        db.session.add(file)
        return file

    @property
    def active_chunks(self):
        return self.chunks.active()

    def delete(self):
        if self.state != 'deleted':
            self.state = 'inactive'


class Chunk(SimpleReprMixin, db.Model):
    class Meta:
        representation = ['id', 'file_id', 'index']

        constraints = {
            'state': {'values': ['inactive', 'active']},
            'index': {'range': {'min': 0}},
            'size': {'range': {'min': 0}},
        }

    __tablename__ = 'chunk'
    __table_args__ = generate_constraints(Meta.constraints) + (
        UniqueConstraint('file_id', 'index', name='uq_chunk_file_id_index'),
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

    size = db.Column(
        db.Integer,
        nullable=False,
    )

    state = db.Column(
        db.Text,
        default='inactive',
        index=True,
        nullable=False,
    )

    file = db.relationship(
        'File',
        back_populates='chunks',
    )

    @classmethod
    def create(cls, file=None, index=None, size=None, state='inactive'):
        chunk = cls(
            file=file,
            index=index,
            size=size,
            state=state,
        )

        db.session.add(chunk)
        return chunk

    @classmethod
    def update_or_create(cls, file=None, index=None, size=None):
        chunk_query = cls.query.filter_by(file=file, index=index)
        chunk = chunk_query.first()

        if not chunk:
            chunk = cls.create(file=file, index=index, size=size)

            try:
                db.session.flush()
            except IntegrityError:
                db.session.rollback()

                chunk = chunk_query.first()
                chunk.size = size
                chunk.state = 'inactive'
        else:
            chunk.size = size
            chunk.state = 'inactive'

        return chunk


class RecordLink(SimpleReprMixin, db.Model):
    class Meta:
        representation = ['id', 'record_from_id', 'record_to_id', 'name']

    __tablename__ = 'record_link'

    id = db.Column(
        db.Integer,
        primary_key=True,
    )

    record_from_id = db.Column(
        db.Integer,
        db.ForeignKey('record.id'),
        nullable=False,
    )

    record_to_id = db.Column(
        db.Integer,
        db.ForeignKey('record.id'),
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

    record_from = db.relationship(
        'Record',
        foreign_keys=record_from_id,
        back_populates='links_to',
    )

    record_to = db.relationship(
        'Record',
        foreign_keys=record_to_id,
        back_populates='linked_from',
    )

    @classmethod
    def create(cls, name=None, data=None, record_from=None, record_to=None):
        record_link = cls(
            name=name,
            data=data,
            record_from=record_from,
            record_to=record_to,
        )

        db.session.add(record_link)
        return record_link


db.Table('record_collection',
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


db.Table('record_tag',
    db.Column(
        'record_id',
        db.Integer,
        db.ForeignKey('record.id'),
        primary_key=True,
    ),
    db.Column(
        'tag_id',
        db.Integer,
        db.ForeignKey('tag.id'),
        primary_key=True,
    ),
)
