# Copyright 2020 Karlsruhe Institute of Technology
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.


import math
from mimetypes import guess_type
from uuid import uuid4

from flask import current_app
from sqlalchemy import UniqueConstraint
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.exc import IntegrityError

from kadi.ext.db import db
from kadi.lib.db import generate_constraints, TimestampMixin, UTCDateTime
from kadi.lib.search.core import SearchableMixin
from kadi.lib.utils import SimpleReprMixin, utcnow

from .extras import ExtrasJSONB


class Record(SimpleReprMixin, SearchableMixin, TimestampMixin, db.Model):
    """Model to represent records."""

    class Meta:
        """Container to store meta class attributes."""

        representation = ['id', 'user_id', 'identifier', 'state', 'visibility']
        """See :class:`.SimpleReprMixin`."""

        search_mapping = 'kadi.modules.records.mappings.RecordMapping'
        """See :class:`.SearchableMixin`."""

        revision = ['identifier', 'title', 'description', 'extras', 'state',
                    'visibility', 'tags[name]']
        """See :func:`kadi.lib.revisions.core.setup_revisions`."""

        permissions = {
            'actions': [
                ('read', 'View this record and its files.'),
                ('update', 'Edit this record and its files.'),
                ('delete', 'Delete this record.'),
                ('permissions', 'Manage permissions for this record.'),
                ('link', 'Link this record with other resources.'),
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
                ('link', 'Link any record with other resources.'),
            ]
        }
        """Possible permissions and roles for records.

        See also :mod:`kadi.modules.permissions`.
        """

        constraints = {
            'identifier': {'length': {'max': 50}},
            'title': {'length': {'max': 150}},
            'description': {'length': {'max': 10000}},
            'state': {'values': ['active', 'deleted']},
            'visibility': {'values': ['private', 'public']},
        }
        """See :func:`kadi.lib.db.generate_constraints`."""

    __tablename__ = 'record'
    __table_args__ = generate_constraints(Meta.constraints)

    id = db.Column(
        db.Integer,
        primary_key=True,
    )
    """The ID of the record, auto incremented."""

    user_id = db.Column(
        db.Integer,
        db.ForeignKey('user.id'),
        nullable=False,
    )
    """The ID of the user that created the record."""

    identifier = db.Column(
        db.Text,
        index=True,
        unique=True,
        nullable=False,
    )
    """The unique identifier of the record.

    Restricted to a maximum length of 50 characters.
    """

    title = db.Column(
        db.Text,
        nullable=False,
    )
    """The title of the record.

    Restricted to a maximum length of 150 characters.
    """

    description = db.Column(
        db.Text,
        nullable=False,
    )
    """The description of the record.

    Restricted to a maximum length of 10k characters.
    """

    plain_description = db.Column(
        db.Text,
        nullable=False,
    )
    """The plain description of the record.

    Equal to the normal description with the difference that most markdown is
    stripped out.
    """

    extras = db.Column(
        ExtrasJSONB,
        nullable=False,
    )
    """The extra metadata of the record.

    The extras are stored in JSON format as an array of (possibly nested)
    objects. Each object has the following properties:

    - **type**: The type of the extra, which is always present and is one of
      ``str``, ``int``, ``float``, ``bool``, ``dict`` or ``list``. Dictionaries
      and lists allow for nested values, the only difference is that list
      values have no keys.
    - **key**: The key of the extra as string, which needs to be unique inside
      each array and needs to be always present, except for list values.
    - **value**: The optional value of the extra according to its type.
      Defaults to ``null`` for simple values and an empty array for nested
      types.
    - **unit**: The optional unit of the value, which is only present when the
      type is one of ``int`` or ``float``. Defaults to ``null``.
    """

    state = db.Column(
        db.Text,
        index=True,
        nullable=False,
    )
    """The state of the record.

    One of ``'active'`` or ``'deleted'``.
    """

    visibility = db.Column(
        db.Text,
        index=True,
        nullable=False,
    )
    """The default visibility of the record.

    One of ``'private'`` or ``'public'``.
    """

    creator = db.relationship(
        'User',
        back_populates='records',
    )

    files = db.relationship(
        'File',
        lazy='dynamic',
        back_populates='record',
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

    tags = db.relationship(
        'Tag',
        secondary='record_tag',
        lazy='dynamic',
        back_populates='records',
    )

    @property
    def active_files(self):
        """Get all active files of a record as a query."""
        return self.files.active()

    @classmethod
    def create(cls, *, creator, identifier, title, description='',
               plain_description='', extras=None, state='active',
               visibility='private'):
        """Create a new record and add it to the database session.

        :param creator: The user that created the record.
        :param identifier: The unique identifier of the record.
        :param title: The title of the record.
        :param description: (optional) The description of the record.
        :param plain_description: (optional) The plain description of the
            record.
        :param extras: (optional) The extra metadata of the record.
        :param state: (optional) The state of the record.
        :param visibility: (optional) The default visibility of the record.
        :return: The new Record object.
        """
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

    def get_files(self):
        # pylint: disable=missing-function-docstring

        # Note: This function is only for convenience for calculation tools and
        # can most likely be removed later.
        return self.active_files.all()

    def delete(self):
        """Set the record's state to ``'deleted'``."""
        self.state = 'deleted'

    def restore(self):
        """Set the record's state to ``'active'``."""
        self.state = 'active'


class File(SimpleReprMixin, TimestampMixin, db.Model):
    """Model to represent files belonging to records."""

    class Meta:
        """Container to store meta class attributes."""

        representation = ['id', 'record_id', 'user_id', 'name', 'size',
                          'mimetype', 'chunk_count', 'state']
        """See :class:`.SimpleReprMixin`."""

        revision = ['name', 'mimetype', 'description', 'state']
        """See :func:`kadi.lib.revisions.core.setup_revisions`."""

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
        """See :func:`kadi.lib.db.generate_constraints`."""

    __tablename__ = 'file'
    __table_args__ = generate_constraints(Meta.constraints)

    id = db.Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid4,
    )
    """The UUID of the file."""

    record_id = db.Column(
        db.Integer,
        db.ForeignKey('record.id'),
        nullable=False,
    )
    """The ID of the record the file belongs to."""

    user_id = db.Column(
        db.Integer,
        db.ForeignKey('user.id'),
        nullable=False,
    )
    """The ID of the user that created the file."""

    name = db.Column(
        db.Text,
        nullable=False,
    )
    """The name of the file.

    Restricted to a maximum length of 256 characters.
    """

    size = db.Column(
        db.BigInteger,
        nullable=False,
    )
    """The size of the file in bytes.

    Must be a value >= 0.
    """

    mimetype = db.Column(
        db.Text,
        nullable=False,
    )
    """MIME type of the file, possibly user-provided.

    Restricted to a maximum length of 256 characters.
    """

    magic_mimetype = db.Column(
        db.Text,
        nullable=True,
    )
    """MIME type based on magic numbers in a file's content.

    Mostly useful for internal usage. Can be ``None`` for files where it does
    not matter or temporarily if the actual file does not exist yet.
    """

    chunk_count = db.Column(
        db.Integer,
        nullable=False,
    )
    """Number of chunks an uploaded file needs to be split into.

    For files that are not uploads, this value can be 0. Must be a value >= 0.
    """

    description = db.Column(
        db.Text,
        nullable=False,
    )
    """The description of the file.

    Restricted to a maximum length of 10k characters.
    """

    state = db.Column(
        db.Text,
        index=True,
        nullable=False,
    )
    """The state of the file.

    One of ``'uploading'``, ``'processing'``, ``'active'``, ``'temporary'``,
    ``'inactive'`` or ``'deleted'``.
    """

    checksum = db.Column(
        db.Text,
        nullable=True,
    )
    """Optional MD5 checksum to verify the integrity of the file.

    Restricted to a maximum length of 256 characters.
    """

    storage_type = db.Column(
        db.Text,
        nullable=False,
    )
    """Storage type of the file

    Currently only ``'local'``.
    """

    creator = db.relationship(
        'User',
        back_populates='files',
    )

    record = db.relationship(
        'Record',
        back_populates='files',
    )

    chunks = db.relationship(
        'Chunk',
        lazy='dynamic',
        back_populates='file',
    )

    @property
    def active_chunks(self):
        """Get all active chunks of a file as query."""
        return self.chunks.active()

    @classmethod
    def create(cls, *, record, creator, name, size, state, checksum=None,
               chunk_count=None, mimetype=None, magic_mimetype=None,
               description='', storage_type='local'):
        """Create a new file and add it to the database session.

        :param record: The record the file belongs to.
        :param creator: The user that created the file.
        :param name: The name of the file.
        :param size: The size of the file in bytes.
        :param state: The state of the file.
        :param checksum: (optional) The checksum of the file.
        :param chunk_count: (optional) The chunk count of the file or 0 for no
            chunks. If not provided explicitely it will be calculated based on
            the file's size and the configured chunk size.
        :param mimetype: (optional) The mimetype of the file. Defaults to a
            mimetype based on the filename or ``'application/octet-stream'``
            if it can not be guessed.
        :param magic_mimetype: The mimetype of the file based on its content.
        :param description: (optional) The description of the file.
        :param storage_type: (optional) The storage type of the file.
        :return: The new File object.
        """
        if chunk_count is None:
            chunksize = current_app.config['FILE_CHUNKSIZE']
            chunk_count = math.ceil(size / chunksize) if size > 0 else 1

        if mimetype is None:
            mimetype = guess_type(name)[0] or 'application/octet-stream'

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

    def delete(self):
        """Set a file's state to ``'inactive'``."""
        if self.state != 'deleted':
            self.state = 'inactive'


class Chunk(SimpleReprMixin, db.Model):
    """Model to represent file chunks."""

    class Meta:
        """Container to store meta class attributes."""

        representation = ['id', 'file_id', 'index']
        """See :class:`.SimpleReprMixin`."""

        constraints = {
            'state': {'values': ['inactive', 'active']},
            'index': {'range': {'min': 0}},
            'size': {'range': {'min': 0}},
        }
        """See :func:`kadi.lib.db.generate_constraints`."""

    __tablename__ = 'chunk'
    __table_args__ = generate_constraints(Meta.constraints) + (
        UniqueConstraint('file_id', 'index', name='uq_chunk_file_id_index'),
    )

    id = db.Column(
        db.Integer,
        primary_key=True,
    )
    """The ID of the chunk, auto incremented."""

    file_id = db.Column(
        UUID(as_uuid=True),
        db.ForeignKey('file.id'),
        nullable=False,
    )
    """The ID of the file the chunk belongs to."""

    index = db.Column(
        db.Integer,
        nullable=False,
    )
    """The index of the chunk inside its file.

    Must be a value >= 0.
    """

    size = db.Column(
        db.Integer,
        nullable=False,
    )
    """The size of the chunk in bytes.

    Must be a value >= 0.
    """

    state = db.Column(
        db.Text,
        default='inactive',
        index=True,
        nullable=False,
    )
    """The state of the chunk.

    One of ``'inactive'`` or ``'active'``.
    """

    file = db.relationship(
        'File',
        back_populates='chunks',
    )

    @classmethod
    def create(cls, *, file, index, size):
        """Create a new chunk and add it to the database session.

        :param file: The file the chunk belongs to.
        :param index: The index of the chunk.
        :param size: The size of the chunk in bytes.
        :return: The new Chunk object.
        """
        chunk = cls(file=file, index=index, size=size)
        db.session.add(chunk)
        return chunk

    @classmethod
    def update_or_create(cls, *, file, index, size):
        """Update an existing chunk or create one if it does not exist yet.

        :param file: The file the chunk belongs to.
        :param index: The index of the chunk.
        :param size: The size of the chunk in bytes.
        :return: New or updated Chunk object.
        """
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
    """Model to represent links between records containing metadata."""

    class Meta:
        """Container to store meta class attributes."""

        representation = ['id', 'record_from_id', 'record_to_id', 'name']
        """See :class:`.SimpleReprMixin`."""

    __tablename__ = 'record_link'

    id = db.Column(
        db.Integer,
        primary_key=True,
    )
    """The ID of the link, auto incremented."""

    record_from_id = db.Column(
        db.Integer,
        db.ForeignKey('record.id'),
        nullable=False,
    )
    """The ID of the record the link points from."""

    record_to_id = db.Column(
        db.Integer,
        db.ForeignKey('record.id'),
        nullable=False,
    )
    """The ID of the record the link points to."""

    name = db.Column(
        db.Text,
        nullable=False,
    )
    """The name/type of the link."""

    data = db.Column(
        JSONB,
        nullable=True,
    )
    """Optional metadata of the link, depending on the type of link."""

    created_at = db.Column(
        UTCDateTime,
        default=utcnow,
        nullable=False,
    )
    """The creation date and time of the link."""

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
    def create(cls, *, name, record_from, record_to, data=None):
        """Create a new link and add it to the database session.

        :param name: The name/type of the link.
        :param record_from: The record the link points from.
        :param record_to: The record the link points to.
        :param data: (optional) Metadata to add to the link.
        :return: The new RecordLink object.
        """
        record_link = cls(
            name=name,
            data=data,
            record_from=record_from,
            record_to=record_to,
        )

        db.session.add(record_link)
        return record_link


# Auxiliary table to link records with collections.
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


# Auxiliary table for record tags.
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
