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


from collections import OrderedDict

from elasticsearch_dsl import analyzer, tokenizer

from kadi.ext.db import db
from kadi.lib.utils import get_class_by_name

from .utils import add_to_index, remove_from_index, search_index


class MappingMixin:
    """Mixin for custom search mappings."""

    trigram_analyzer = analyzer(
        'trigram_analyzer',
        tokenizer=tokenizer(
            'trigram',
            'ngram',
            min_gram=3,
            max_gram=3,
        ),
        filter=['lowercase'],
    )

    @classmethod
    def get_attributes(cls):
        """Get a list of all attributes from a mapping class."""
        properties = cls._doc_type.mapping.properties
        return list(properties._params['properties'].keys())


class SearchableMixin:
    """Mixin for SQLALchemy models to add support for searching.

    The columns to index have to be specified in a mapping class, which has to
    be configured with its fully qualified name using ``Meta.search_mapping``.

    **Example:**

    .. code-block:: python3

        class Foo:
            class Meta:
                search_mapping = 'kadi.modules.record.mapping.RecordMapping'

    After calling :meth:`register_search_listeners`, the search index will
    automatically get updated whenever an object is created or deleted or if
    any of the indexed columns (or the ``state`` column, if present) are
    updated using :func:`add_to_index` and :func:`remove_from_index`.
    """

    @classmethod
    def get_mapping_class(cls):
        """Convenience method to get the mapping class of a model."""
        return get_class_by_name(cls.Meta.search_mapping)

    @classmethod
    def search(cls, query, start=0, end=10, sort='_score', filter_ids=None,
               highlight_fields=None, highlight_options=None):
        """Query the search index corresponding to this model.

        Uses :func:`search_index`, but returns the actual results instead of
        the raw search response.

        :param query: See :func:`search_index`.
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

        if response is None or not response.hits:
            return [], 0

        hits = OrderedDict([(int(hit.meta.id), hit) for hit in response.hits])
        ids = list(hits.keys())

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
            session._changes = {'add': [], 'remove': []}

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
                    # searchable attributes or in the state (if present).
                    attrs = obj.get_mapping_class().get_attributes()
                    attrs.append('state')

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
                add_to_index(obj)

            for obj in session._changes['remove']:
                remove_from_index(obj)

            del session._changes

    @classmethod
    def _after_rollback_search(cls, session):
        if hasattr(session, '_changes'):
            del session._changes

    @classmethod
    def register_search_listeners(cls):
        """Register listeners to automatically update the search index.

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
