from datetime import datetime

import sqlalchemy

from kadi.ext.db import db
from kadi.lib.search.search import add_to_index, remove_from_index, search_index
from kadi.lib.utils import rgetattr

class SimpleReprMixin():
    def __repr__(self):
        attrs = rgetattr(self, 'Meta.representation', None) or self.__dict__
        return '{}({})'.format(
            self.__class__.__name__,
            ', '.join('{}={!r}'.format(
                attr,
                getattr(self, attr),
            ) for attr in attrs),
        )

class TimestampMixin():
    created_at = db.Column(
        db.DateTime,
        default=datetime.utcnow,
        nullable=False,
    )

    last_modified = db.Column(
        db.DateTime,
        default=datetime.utcnow,
        nullable=False,
    )

    @classmethod
    def before_flush(cls, session, flush_context, instances):
        for obj in list(session.dirty) + list(session.deleted):
            if isinstance(obj, cls):
                obj.last_modified = datetime.utcnow()

db.event.listen(db.session, 'before_flush', TimestampMixin.before_flush)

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
