import sqlalchemy

from .elasticsearch import es
from kadi.ext.db import db
from kadi.lib.utils import rgetattr

def add_to_index(index, obj):
    body = {}
    for attr in rgetattr(obj, 'Meta.searchable', []):
        body[attr] = getattr(obj, attr, '')
    es.index(index=index, id=obj.id, body=body)

def remove_from_index(index, obj):
    es.delete(index=index, id=obj.id)

def search_index(index, query, page=1, per_page=10, filter_ids=[]):
    body = {
        'query': {
            'bool': {
                'must': {'multi_match': {'query': query, 'fields': ['*']}},
                'filter': {'ids': {'values': filter_ids}},
            },
        },
        'from': (page - 1) * per_page,
        'size': per_page,
    }

    results = es.search(index=index, body=body)

    hits = [int(hit['_id']) for hit in results['hits']['hits']]
    total = results['hits']['total']['value']

    return hits, total

class SearchableMixin():
    @classmethod
    def search(cls, query, page=1, per_page=10, filter_ids=[], ids_only=False):
        ids, total = search_index(
            cls.__tablename__,
            query,
            page=page,
            per_page=per_page,
            filter_ids=filter_ids,
        )

        if ids_only:
            return ids, total

        if not ids:
            return cls.query.filter(sqlalchemy.sql.false()), 0

        when = []
        for i, id in enumerate(ids):
            when.append((id, i))

        objects = cls.query. \
            filter(cls.id.in_(ids)). \
            order_by(db.case(when, value=cls.id))

        return objects, total

    @classmethod
    def before_flush(cls, session, flush_context, instances):
        if not getattr(session, '_changes', None):
            session._changes = {
                'new': list(session.new),
                'dirty': list(session.dirty),
                'deleted': list(session.deleted),
            }
        else:
            session._changes['new'] += list(session.new)
            session._changes['dirty'] += list(session.dirty)
            session._changes['deleted'] += list(session.deleted)

    @classmethod
    def after_commit(cls, session):
        if not getattr(session, '_changes', None):
            return
        for obj in session._changes['new']:
            if isinstance(obj, cls):
                add_to_index(obj.__tablename__, obj)
        for obj in session._changes['dirty']:
            if isinstance(obj, cls):
                if getattr(session, 'state', 'active') == 'active':
                    add_to_index(obj.__tablename__, obj)
                else:
                    remove_from_index(obj.__tablename__, obj)
        for obj in session._changes['deleted']:
            if isinstance(obj, cls):
                remove_from_index(obj.__tablename__, obj)
        session._changes = None

    @classmethod
    def after_rollback(cls, session):
        session._changes = None

db.event.listen(db.session, 'before_flush', SearchableMixin.before_flush)
db.event.listen(db.session, 'after_commit', SearchableMixin.after_commit)
db.event.listen(db.session, 'after_rollback', SearchableMixin.after_rollback)
