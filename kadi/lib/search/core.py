from elasticsearch.exceptions import RequestError
from elasticsearch_dsl import Search
from flask import current_app
from sqlalchemy.dialects.postgresql import JSONB

from .elasticsearch import es
from kadi.ext.db import db
from kadi.lib.db import get_column_type, is_column
from kadi.lib.utils import rgetattr, timestamp


class SearchableMixin:
    @classmethod
    def search(cls, query, page=1, per_page=10, sort='_score',
               filter_ids=None):
        ids, total = search_index(
            cls.__tablename__,
            query,
            page=page,
            per_page=per_page,
            filter_ids=filter_ids,
            sort=sort,
        )

        if not ids:
            return [], total

        when = []
        for index, id in enumerate(ids):
            when.append((id, index))

        objects = cls.query. \
            filter(cls.id.in_(ids)). \
            order_by(db.case(when, value=cls.id))

        return objects.all(), total

    @classmethod
    def before_flush(cls, session, flush_context, instances):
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
            if isinstance(obj, cls) and session.is_modified(obj):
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
    def after_commit(cls, session):
        if hasattr(session, '_changes'):
            for obj in session._changes['add']:
                add_to_index(obj.__tablename__, obj)
            for obj in session._changes['remove']:
                remove_from_index(obj.__tablename__, obj)
            del session._changes

    @classmethod
    def after_rollback(cls, session):
        if hasattr(session, '_changes'):
            del session._changes


db.event.listen(db.session, 'before_flush', SearchableMixin.before_flush)
db.event.listen(db.session, 'after_commit', SearchableMixin.after_commit)
db.event.listen(db.session, 'after_rollback', SearchableMixin.after_rollback)


def create_index(index, use_alias=True):
    if not es.indices.exists(index):
        if use_alias:
            name = '{}_{}'.format(index, timestamp())
            body = {'aliases': {index: {}}}
        else:
            name = index
            body = {}

        es.indices.create(index=name, body=body)


def _convert_json(value):
    if isinstance(value, list):
        results = []
        for val in value:
            results.append(_convert_json(val))
        return results
    elif isinstance(value, dict):
        results = {}
        for key, val in value.items():
            results[key] = _convert_json(val)
        return results
    else:
        return str(value)


def add_to_index(index, obj):
    create_index(index)

    body = {}
    for attr in rgetattr(obj, 'Meta.search_index', []):
        # For now only simple columns are supported.
        if is_column(obj.__class__, attr):
            value = getattr(obj, attr)

            # Convert all JSON values to string for now as their types might
            # differ which will cause issues with the search schema.
            if isinstance(get_column_type(obj.__class__, attr), JSONB):
                value = _convert_json(value)

            body[attr] = value

    try:
        es.index(index=index, id=obj.id, body=body)
    except RequestError as e:
        current_app.logger.exception(e)


def remove_from_index(index, obj):
    es.delete(index=index, id=obj.id)


def search_index(index, query, page=1, per_page=10, sort='_score',
                 filter_ids=None):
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

    search = search.sort(sort)
    search = search[(page - 1) * per_page:page * per_page]

    response = search.execute()

    results = [result.meta.id for result in response]
    total = response.hits.total.value
    return results, total
