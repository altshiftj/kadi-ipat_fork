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


from elasticsearch.exceptions import NotFoundError, RequestError
from elasticsearch_dsl import Search
from flask import current_app
from sqlalchemy.dialects.postgresql import JSONB

from kadi.ext.db import db
from kadi.lib.db import get_column_type, is_column
from kadi.lib.format import timestamp
from kadi.lib.utils import rgetattr

from .elasticsearch import es


class SearchableMixin:
    """Mixin for SQLALchemy models to index columns for searching.

    The columns to index have to be specified in a ``Meta.search_index``
    attribute of the inheriting class. It should be a list of strings
    specifying the attribute names.

    **Example:**

    .. code-block:: python3

        class Foo:
            class Meta:
                search_index = ['bar', 'baz']

    After calling :meth:`register_search_listeners` the search index will
    automatically get updated whenever an object is created or deleted or if
    any of the indexed columns (or the ``state`` column, if present) are
    updated using :func:`add_to_index` and :func:`remove_from_index`.
    """

    @classmethod
    def search(cls, query, start=0, end=10, sort='_score', filter_ids=None,
               highlight_fields=None, highlight_options=None):
        """Query the search index corresponding to this model.

        Uses :func:`search_index`, but returns the actual results instead of
        the raw search response.

        :param query: The search query.
        :param start: (optional) See :func:`search_index`.
        :param end: (optional) See :func:`search_index`.
        :param sort: (optional) See :func:`search_index`.
        :param filter_ids: (optional) See :func:`search_index`.
        :param highlight_fields: (optional) If given, each result will have an
            additional ``_highlights`` attribute containing a dictionary
            mapping fields containing a highlight to a list of all highlighted
            fragments for that field. See also :func:`search_index`.
        :param highlight_options: (optional) See :func:`search_index`.
        :return: A tuple containing a list of the search results and the total
            amount of hits.
        """
        response = search_index(
            cls.__tablename__,
            query,
            start=start,
            end=end,
            sort=sort,
            filter_ids=filter_ids,
            highlight_fields=highlight_fields,
            highlight_options=highlight_options,
        )

        hits = {int(hit.meta.id): hit for hit in response.hits}
        ids = list(hits.keys())

        if not hits:
            return [], 0

        when = []
        for index, id in enumerate(ids):
            when.append((id, index))

        results = cls.query \
            .filter(cls.id.in_(ids)) \
            .order_by(db.case(when, value=cls.id)) \
            .all()

        if highlight_fields is not None:
            for result in results:
                hit = hits[result.id]
                result._highlights = {}

                if hasattr(hit.meta, 'highlight'):
                    for field, fragments in \
                            hit.meta.highlight.to_dict().items():
                        result._highlights[field] = fragments

        return results, response.hits.total.value


    @classmethod
    def _before_flush_search(cls, session, flush_context, instances):
        if not hasattr(session, '_changes'):
            session._changes = {
                'add': [],
                'remove': [],
            }

        for obj in session.new:
            if isinstance(obj, cls):
                session._changes['add'].append(obj)
        for obj in session.deleted:
            if isinstance(obj, cls):
                session._changes['remove'].append(obj)
        for obj in session.dirty:
            if (isinstance(obj, cls)
                    and session.is_modified(obj, include_collections=True)):
                state = db.inspect(obj)

                for attr in state.attrs:
                    history = attr.load_history()

                    # Only reindex objects with relevant changes in the
                    # searchable attributes or in the state.
                    attrs = rgetattr(obj, 'Meta.search_index', []) + ['state']
                    if history.has_changes() and attr.key in attrs:
                        if getattr(obj, 'state', 'active') == 'active':
                            if obj not in session._changes['add']:
                                session._changes['add'].append(obj)

                            if obj in session._changes['remove']:
                                session._changes['remove'].remove(obj)
                        else:
                            if obj not in session._changes['remove']:
                                session._changes['remove'].append(obj)

                            if obj in session._changes['add']:
                                session._changes['add'].remove(obj)
                        break

    @classmethod
    def _after_commit_search(cls, session):
        if hasattr(session, '_changes'):
            for obj in session._changes['add']:
                add_to_index(obj.__tablename__, obj)
            for obj in session._changes['remove']:
                remove_from_index(obj.__tablename__, obj)
            del session._changes

    @classmethod
    def _after_rollback_search(cls, session):
        if hasattr(session, '_changes'):
            del session._changes

    @classmethod
    def register_search_listeners(cls):
        """Register a listener to automatically update the search index.

        Uses SQLAlchemy's 'before_flush', 'after_commit' and 'after_rollback'
        events.
        """
        db.event.listen(
            db.session,
            'before_flush',
            cls._before_flush_search,
            propagate=True,
        )
        db.event.listen(
            db.session,
            'after_commit',
            cls._after_commit_search,
            propagate=True,
        )
        db.event.listen(
            db.session,
            'after_rollback',
            cls._after_rollback_search,
            propagate=True,
        )


def create_index(name, use_alias=True):
    """Create a new elasticsearch index if it does not exist yet.

    :param name: The name of the index.
    :param use_alias: (optional) Flag indicating if the given name should be
        treated as an alias. This makes it easier to switch out indices later
        by simply changing what the alias points to. The actual name of the
        index will be in the form of ``'<name>_<timestamp>'``.
    """
    if not es.indices.exists(name):
        if use_alias:
            body = {'aliases': {name: {}}}
            name = '{}_{}'.format(name, timestamp())
        else:
            body = {}

        es.indices.create(index=name, body=body)


def _convert_json(value):
    if isinstance(value, list):
        results = []
        for val in value:
            results.append(_convert_json(val))
        return results

    if isinstance(value, dict):
        results = {}
        for key, val in value.items():
            results[key] = _convert_json(val)
        return results

    return str(value)


def add_to_index(index, obj):
    """Add an object to a specific search index.

    If the specified index does not exist yet, it will be created using
    :func:`create_index` with an alias of the given index name.

    At the moment, only simple columns (i.e. no relationships) are supported.
    JSON columns will work if their structure is always the same. However, at
    the moment all values (also those nested inside arrays or objects) will be
    converted to strings before indexing.

    :param index: The name of the search index.
    :param obj: The object to index, which needs to specify its columns that
        should be indexed, see :class:`SearchableMixin`. It also needs an
        ``id`` attribute, which will be used as the ID of the indexed document
        (as string).
    :return: ``True`` if the object was indexed successfully, ``False``
        otherwise.
    """
    create_index(index)

    body = {}
    for attr in rgetattr(obj, 'Meta.search_index', []):
        if is_column(obj.__class__, attr):
            value = getattr(obj, attr)

            # Convert all JSON values to string for now as their types might
            # differ, which will not work once the search schema is set.
            if isinstance(get_column_type(obj.__class__, attr), JSONB):
                value = _convert_json(value)

            body[attr] = value

    try:
        es.index(index=index, id=obj.id, body=body)
        return True
    except RequestError as e:
        current_app.logger.exception(e)
        return False


def remove_from_index(index, obj):
    """Remove an object from a specific search index.

    :param index: The name of the search index.
    :param obj: The object to remove from the index.
    :return: ``True`` if the object was removed successfully, ``False``
        otherwise.
    """
    try:
        es.delete(index=index, id=obj.id)
        return True
    except NotFoundError:
        return False


def search_index(index, query, start=0, end=10, sort='_score', filter_ids=None,
                 highlight_fields=None, highlight_options=None):
    """Query a specific search index.

    :param index: The name of the search index.
    :param query: The search query.
    :param start: (optional) The start index of the results to return.
    :param end: (optional) The end index of the results to return.
    :param sort: (optional) The name of a field to sort on (note that not all
        field types are sortable).
    :param filter_ids: (optional) A list of IDs to restrict the search results
        to.
    :param highlight_fields: (optional) A list of fields to highlight. No
        fields will be highlighted if not specified.
    :param highlight_options: (optional) A dictionary containing options used
        for highlighting.
    :return: A response object as returned by the Elasticsearch DSL.
    """

    # Check if the index and mapping exists, as those are created dynamically
    # only after the first object has been indexed.
    if not (es.indices.exists(index)
            and list(es.indices.get_mapping(index).values())[0]['mappings']):
        return [], 0

    search = Search(using=es, index=index)

    if query:
        search = search.query(
            'multi_match',
            query=query,
            fields=['*'],
            fuzziness='AUTO',
        )

    if filter_ids is not None:
        search = search.filter('ids', values=filter_ids)

    if highlight_fields:
        for field in highlight_fields:
            search = search.highlight(field)

        if highlight_options:
            search = search.highlight_options(**highlight_options)

    search = search.sort(sort)
    search = search[start:end]

    return search.execute()
