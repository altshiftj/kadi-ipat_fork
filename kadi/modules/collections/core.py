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


import json

from flask_login import current_user
from sqlalchemy.exc import IntegrityError

from kadi.ext.db import db
from kadi.lib.conversion import strip_markdown
from kadi.lib.db import update_object
from kadi.lib.resources.utils import search_resources
from kadi.lib.tags.models import Tag
from kadi.modules.permissions.core import get_permitted_objects
from kadi.modules.permissions.utils import setup_default_object_permissions
from kadi.modules.records.core import get_export_data as get_record_export_data
from kadi.modules.records.models import Record

from .models import Collection
from .schemas import CollectionSchema


def create_collection(*, identifier, title, creator=None, description='',
                      tags=None, state='active', visibility='private'):
    """Convenience function to create a new collection.

    Uses :meth:`.Collection.create` to create the collection and also sets up
    the permissions of the given user as 'admin' of the collection using
    :func:`kadi.modules.permissions.utils.setup_default_object_permissions`.

    :param identifier: See :attr:`.Collection.identifier`.
    :param title: See :attr:`.Collection.title`.
    :param creator: (optional) The user that created the collection. Defaults
        to the current user.
    :param description: (optional) See :attr:`.Collection.description`.
    :param tags: (optional) A list of tag names to tag the collection with. See
        :meth:`.Tag.tag_object`.
    :param state: (optional) See :attr:`.Collection.state`.
    :param visibility: (optional) See :attr:`.Collection.visibility`.
    :return: The created collection.
    """
    creator = creator if creator is not None else current_user

    collection = Collection.create(
        creator=creator,
        identifier=identifier,
        title=title,
        description=description,
        plain_description=strip_markdown(description),
        state=state,
        visibility=visibility,
    )

    try:
        if tags is not None:
            Tag.tag_object(collection, tags)

        db.session.flush()
    except IntegrityError:
        db.session.rollback()
        return None

    setup_default_object_permissions(collection, creator, 'admin')

    return collection


def update_collection(collection, tags=None, **kwargs):
    r"""Convenience function to update an existing collection.

    :param collection: The collection to update.
    :param tags: (optional) A list of tag names to tag the collection with. See
        :meth:`.Tag.tag_object`.
    :param \**kwargs: Keyword arguments that will be passed to
        :func:`kadi.lib.db.update_object`.
    :return: ``True`` if the collection was updated successfully, ``False``
        otherwise.
    """
    update_object(collection, **kwargs)

    if 'description' in kwargs:
        collection.plain_description = strip_markdown(kwargs['description'])

    try:
        if tags is not None:
            Tag.tag_object(collection, tags)

        db.session.flush()
    except IntegrityError:
        db.session.rollback()
        return False

    return True


def search_collections(query, page=1, per_page=10, sort='_score', tags=None,
                      highlight=False, collections_query=None):
    """Convenience function to search for and filter collections.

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
    :param tags: (optional) A list of tag names to filter the collections with
        before searching. All given tags are filtered using an *OR* operation.
    :param collections_query: (optional) The base query to filter the search
        results with. Defaults to a query containing all collections the
        current user has permission to read.
    :return: The search results as returned by
        :func:`kadi.lib.resources.utils.search_resources`.
    """
    if not collections_query:
        collections_query = get_permitted_objects(
                current_user,
                'read',
                'collection',
            ).active()

    if tags:
        collections_query = collections_query \
            .join(Collection.tags) \
            .filter(Tag.name.in_(tags))

    return search_resources(
        Collection,
        query=query,
        page=page,
        per_page=per_page,
        sort=sort,
        filter_ids=[c.id for c in collections_query],
        highlight=highlight,
    )


def get_export_data(collection, export_type=None):
    """Export the (meta)data of a collection and its records in a given format.

    :param collection: The collection to export.
    :param export_type: (optional) The export format, currently only
        ``'json'``. If not given, defaults to the 'raw' serialized data.
    :return: The exported data.
    """
    schema = CollectionSchema(exclude=['_actions', '_links', 'creator',
                                       'plain_description'])
    data = schema.dump(collection)

    record_ids = get_permitted_objects(current_user, 'read', 'record') \
        .active() \
        .with_entities(Record.id)

    data['records'] = []
    for record in collection.records.filter(Record.id.in_(record_ids)):
        record_data = get_record_export_data(record)
        data['records'].append(record_data)

    if export_type == 'json':
        return json.dumps(
            data,
            indent=2,
            sort_keys=True,
            ensure_ascii=False,
        )

    return data
