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


from flask_login import current_user
from sqlalchemy.exc import IntegrityError

from kadi.ext.db import db
from kadi.lib.conversion import strip_markdown
from kadi.lib.db import update_object
from kadi.lib.resources.utils import search_resources
from kadi.lib.revisions.core import create_revision
from kadi.lib.tags.models import Tag
from kadi.modules.permissions.core import get_permitted_objects
from kadi.modules.permissions.utils import (
    delete_permissions,
    setup_default_object_permissions,
)

from .files import remove_files
from .models import File, Record


def create_record(*, identifier, title, creator=None, description='',
                  extras=None, tags=None, state='active',
                  visibility='private'):
    """Create a new record.

    Uses :meth:`.Record.create` to create the record and also sets up the
    permissions of the given user as 'admin' of the record using
    :func:`kadi.modules.permissions.utils.setup_default_object_permissions`.

    :param identifier: See :attr:`.Record.identifier`.
    :param title: See :attr:`.Record.title`.
    :param creator: (optional) The user that created the record. Defaults to
        the current user.
    :param description: (optional) See :attr:`.Record.description`.
    :param extras: (optional) See :attr:`.Record.extras`.
    :param tags: (optional) A list of tag names to tag the record with. See
        :meth:`.Tag.tag_object`.
    :param state: (optional) See :attr:`.Record.state`.
    :param visibility: (optional) See :attr:`.Record.visibility`.
    :return: The created record.
    """
    creator = creator if creator is not None else current_user

    record = Record.create(
        creator=creator,
        identifier=identifier,
        title=title,
        description=description,
        plain_description=strip_markdown(description),
        extras=extras,
        state=state,
        visibility=visibility,
    )

    if tags is not None:
        Tag.tag_object(record, tags)

    try:
        db.session.flush()
    except IntegrityError:
        db.session.rollback()
        return None

    setup_default_object_permissions(record, creator, 'admin')
    create_revision(record, user=creator)

    return record


def update_record(record, tags=None, **kwargs):
    r"""Update an existing record.

    :param record: The record to update.
    :param tags: (optional) A list of tag names to tag the record with. See
        :meth:`.Tag.tag_object`.
    :param \**kwargs: Keyword arguments that will be passed to
        :func:`kadi.lib.db.update_object`.
    :return: ``True`` if the record was updated successfully, ``False``
        otherwise.
    """
    if record.state != 'active':
        return False

    update_object(record, **kwargs)

    if 'description' in kwargs:
        record.plain_description = strip_markdown(kwargs['description'])

    if tags is not None:
        Tag.tag_object(record, tags)

    try:
        db.session.flush()
    except IntegrityError:
        db.session.rollback()
        return False

    create_revision(record)

    return True


def delete_record(record):
    """Delete an existing record.

    This will perform a soft deletion, i.e. the records's state will be set to
    ``'deleted'``

    :param record: The record to delete.
    """
    record.state = 'deleted'
    create_revision(record)


def purge_record(record):
    """Purge an existing record.

    This will completely delete the record from the database including all it's
    files.

    :param record: The record to delete.
    """
    record.links_to = []
    record.links_from = []
    record.collections = []
    record.groups = []

    record.revisions.delete(synchronize_session='fetch')

    delete_permissions('record', record.id)
    remove_files(record.files)

    db.session.delete(record)


def restore_record(record):
    """Restore a deleted record.

    :param record: The record to restore.
    """
    if record.state == 'deleted':
        record.state = 'active'
        create_revision(record)


def search_records(query, page=1, per_page=10, sort='_score', highlight=False,
                   tags=None, mimetypes=None, records_query=None):
    """Convenience function to search for and filter records.

    Uses :func:`kadi.lib.resources.utils.search_resources`.

    :param query: See :func:`kadi.lib.resources.utils.search_resources`.
    :param page: (optional) See
        :func:`kadi.lib.resources.utils.search_resources`.
    :param per_page: (optional) See
        :func:`kadi.lib.resources.utils.search_resources`.
    :param sort: (optional) See
        :func:`kadi.lib.resources.utils.search_resources`.
    :param highlight: (optional) See
        :func:`kadi.lib.resources.utils.search_resources`.
    :param tags: (optional) A list of tag names to filter the records with
        before searching. All given tags are filtered using an *OR* operation.
    :param mimetypes: (optional) A list of MIME types to filter the records
        with before searching based on a record's files. All given MIME types
        are filtered using an *OR* operation.
    :param records_query: (optional) The base query to filter the search
        results with. Defaults to a query containing all records the current
        user has permission to read.
    :return: The search results as returned by
        :func:`kadi.lib.resources.utils.search_resources`.
    """
    if not records_query:
        records_query = get_permitted_objects(current_user, 'read', 'record') \
            .active()

    if mimetypes:
        records_query = records_query \
            .join(Record.files) \
            .filter(File.mimetype.in_(mimetypes), File.state == 'active')

    if tags:
        records_query = records_query \
            .join(Record.tags) \
            .filter(Tag.name.in_(tags))

    record_ids = records_query.with_entities(Record.id)
    record_ids = [record_id[0] for record_id in record_ids]

    return search_resources(
        Record,
        query=query,
        page=page,
        per_page=per_page,
        sort=sort,
        filter_ids=record_ids,
        highlight=highlight,
    )
