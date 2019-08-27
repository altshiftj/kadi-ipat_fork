from collections import OrderedDict
from contextlib import contextmanager
from datetime import datetime

from flask import g
from flask_login import current_user
from marshmallow import fields, post_dump
from sqlalchemy.dialects.postgresql import JSONB

from .utils import get_column_type
from kadi.ext.db import db
from kadi.lib.db.utils import generate_constraints, is_many_relationship
from kadi.lib.flask import get_proxied_object, url_for
from kadi.lib.schemas import KadiSchema
from kadi.lib.utils import SimpleReprMixin
from kadi.modules.accounts.users import get_permitted_users

class Revision(SimpleReprMixin, db.Model):

    class Meta():
        representation = ['id', 'timestamp', 'user_id', 'transaction_type']

        constraints = {
            'transaction_type': {'values': ['create', 'update', 'delete']},
        }

    __tablename__ = 'revision'
    __table_args__ = generate_constraints(Meta.constraints)


    id = db.Column(
        db.Integer,
        primary_key=True,
    )

    timestamp = db.Column(
        db.DateTime,
        default=datetime.utcnow,
        nullable=False,
    )

    transaction_type = db.Column(
        db.Text,
        nullable=False,
    )

    user_id = db.Column(
        db.Integer,
        db.ForeignKey('user.id'),
        nullable=False,
    )

    user = db.relationship('User')

    @classmethod
    def create(cls, user=None, transaction_type=None):
        revision = cls(user=user, transaction_type=transaction_type)
        db.session.add(revision)
        return revision

class RevisionSchema(KadiSchema):

    timestamp = fields.DateTime(dump_only=True)

    transaction_type = fields.String(dump_only=True)

    user = fields.Nested('UserSchema', dump_only=True)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.permissions = [u.id for u in get_permitted_users()]

    @post_dump
    def post_dump(self, data, **kwargs):
        if 'user' in data and data['user']['id'] not in self.permissions:
            del data['user']
        return data

class ObjectRevisionSchema(KadiSchema):

    id = fields.Integer(dump_only=True)

    revision = fields.Nested('RevisionSchema', dump_only=True)

    object_id = fields.Method('generate_object_id')

    data = fields.Method('generate_data')

    diff = fields.Method('generate_diff')

    _links = fields.Method('generate_links')

    def __init__(self, *args, schema=None, api_endpoint=None,
                 view_endpoint=None, endpoint_args=None, object_url=None,
                 **kwargs):
        super().__init__(*args, **kwargs)
        self.schema = schema
        self.api_endpoint = api_endpoint
        self.view_endpoint = view_endpoint
        self.endpoint_args = endpoint_args if endpoint_args is not None else {}
        self.object_url = object_url

    @post_dump
    def post_dump(self, data, **kwargs):
        if 'data' in data and data['data'] is None:
            del data['data']
        if 'diff' in data and data['diff'] is None:
            del data['diff']
        if '_links' in data and data['_links'] is None:
            del data['_links']
        return data

    def generate_object_id(self, obj):
        return getattr(obj, obj._model_class.__tablename__ + '_id')

    def generate_data(self, obj):
        if self.schema:
            cols, rels = _get_revision_columns(obj._model_class)

            data = self.schema(only=cols).dump(obj)

            # As relationships are stored as JSON columns in the revision, get
            # those directly.
            for rel, _ in rels:
                data[rel] = getattr(obj, rel)
            return data
        return None

    def generate_diff(self, obj):
        if self.schema:
            return _get_revision_diff(obj, self.schema)
        return None

    def generate_links(self, obj):
        if (self.api_endpoint or (g.internal_api_call
                and (self.view_endpoint or self.object_url))):
            links = {}

            if self.api_endpoint:
                links['self'] = url_for(
                    self.api_endpoint,
                    revision_id=obj.id,
                    **self.endpoint_args,
                )

            if g.internal_api_call:
                if self.view_endpoint:
                    links['view'] = url_for(
                        self.view_endpoint,
                        revision_id=obj.id,
                        _external=True,
                        **self.endpoint_args,
                    )

                if self.object_url:
                    links['view_object'] = self.object_url

            return links
        return None

def _get_revision_columns(model):
    cols = []
    rels = []

    for revision in model.Meta.revision:
        # For relationships, the values in the brackets specify the attributes
        # that should be saved for each (or possibly just one) object.
        if '[' in revision and ']' in revision:
            start = revision.index('[')
            end = revision.index(']')

            rel = revision[:start]
            attrs = revision[start + 1:end].split(',')
            attrs = [attr.strip() for attr in attrs]

            rels.append((rel, attrs))
        else:
            cols.append(revision)

    return cols, rels

def _get_revision_diff(revision, schema):
    cols, rels = _get_revision_columns(revision._model_class)

    schema = schema(only=cols)

    data = schema.dump(revision)
    prev_data = schema.dump(revision.parent) if revision.parent else {}

    # As relationships are stored as JSON columns in the revision, get those
    # directly.
    for rel, _ in rels:
        data[rel] = getattr(revision, rel)
        if revision.parent:
            prev_data[rel] = getattr(revision.parent, rel)

    diff = {}
    for key, value in data.items():
        prev_value = prev_data.get(key)

        # Now that everything is a string, just do a simple string comparison.
        if value != prev_value:
            diff[key] = {
                'new': value,
                'prev': prev_value,
            }

    return diff

def _to_primitive_type(value):
    # When dealing with non-primitive types, just convert them to strings for
    # now.
    if not (isinstance(value, str) or isinstance(value, int)
            or isinstance(value, float) or isinstance(value, bool)):
        return str(value)
    return value

def _create_revision(obj, transaction_type):
    try:
        # This way a different user (or none) than the current one (if one
        # exists at all) can be specified elsewhere.
        user = g.rev_user
    except AttributeError:
        user = get_proxied_object(current_user)
        user = user if user is not None and user.is_authenticated else None

    if not user:
        return

    cols, rels = _get_revision_columns(obj.__class__)

    revision = Revision.create(
        user=user,
        transaction_type=transaction_type,
    )

    parent = obj._revision_class.query \
        .join(Revision) \
        .join(obj.__class__) \
        .filter(obj.__class__.id == obj.id) \
        .order_by(Revision.timestamp.desc()) \
        .first()

    object_revision = obj._revision_class()

    object_revision.revision = revision
    object_revision.parent = parent
    setattr(object_revision, obj.__tablename__, obj)

    for col in cols:
        setattr(object_revision, col, getattr(obj, col))

    for rel, attrs in rels:
        rel_objs = getattr(obj, rel)

        # SQLAlchemy will try to flush before querying relationships, but the
        # session is already flushing.
        with db.session.no_autoflush:
            if is_many_relationship(obj.__class__, rel):
                # For many relationships, use a list of (ordered) dictionaries.
                results = []

                # Always order by id to get predictable results.
                for rel_obj in rel_objs.order_by('id'):
                    values = OrderedDict()

                    for attr in attrs:
                        values[attr] = _to_primitive_type(
                            getattr(rel_obj, attr))

                    results.append(values)
            else:
                # Otherwhise we use a single (ordered) dictionary.
                results = OrderedDict()
                for attr in attrs:
                    results[attr] = _to_primitive_type(getattr(rel_objs, attr))

            setattr(object_revision, rel, results)

    db.session.add(object_revision)

def _register_listener(model):
    cols, rels = _get_revision_columns(model)
    rel_keys = [rel[0] for rel in rels]

    # The flush events are the only ones that work here. However, if multiple
    # flushes are issued before a commit, multiple revisions will be created
    # (so no_autoflush should be used where appropriate).
    @db.event.listens_for(db.session, 'after_flush')
    def after_flush(session, flush_context):

        for obj in session.new:
            if isinstance(obj, model):
                _create_revision(obj, 'create')

        for obj in session.deleted:
            if isinstance(obj, model):
                _create_revision(obj, 'delete')

        for obj in session.dirty:
            if isinstance(obj, model) and session.is_modified(obj):
                state = db.inspect(obj)

                for attr in state.attrs:
                    history = attr.load_history()
                    # Only create revisions for relevant changes.
                    if (history.has_changes() and (attr.key in cols
                            or attr.key in rel_keys)):
                        _create_revision(obj, 'update')
                        break

def _make_revision_model(model, classname, tablename):
    cols, rels = _get_revision_columns(model)

    class_dict = {
        '__tablename__': tablename,

        'Meta': type('Meta', (), {
            'representation': (['revision_id', model.__tablename__ + '_id']
                               + cols),
        }),

        '_model_class': model,

        'id': db.Column(
            db.Integer,
            primary_key=True,
        ),

        model.__tablename__ + '_id': db.Column(
            get_column_type(model, 'id'),
            db.ForeignKey(model.__tablename__ + '.id'),
            nullable=False,
        ),

        'revision_id': db.Column(
            db.Integer,
            db.ForeignKey('revision.id'),
            nullable=False,
        ),

        tablename + '_id': db.Column(
            db.Integer,
            db.ForeignKey(tablename + '.id'),
            nullable=True,
        ),

        model.__tablename__: db.relationship(model.__name__),

        'revision': db.relationship('Revision'),

        'parent': db.relationship(classname, remote_side=classname + '.id'),
    }

    for col in cols:
        if col not in class_dict:
            class_dict[col] = db.Column(
                get_column_type(model, col),
                nullable=True,
            )

    for rel in rels:
        if rel[0] not in class_dict:
            # Simply use JSON to store the relationship values, possibly as
            # list.
            class_dict[rel[0]] = db.Column(
                JSONB,
                nullable=True,
            )

    return type(classname, (SimpleReprMixin, db.Model), class_dict)

def setup_revisions(model, class_suffix='Revision', table_suffix='revision'):
    classname = model.__name__ + class_suffix
    tablename = '{}_{}'.format(model.__tablename__, table_suffix)

    # Stops SQLAlchemy from complaining on server reload.
    if db.metadata.tables.get(tablename) is not None:
        return

    _register_listener(model)
    revision_model = _make_revision_model(model, classname, tablename)

    model._revision_class = revision_model
    model.revisions = db.relationship(revision_model, lazy='dynamic')

@contextmanager
def revision_context(user, autoflush=True):
    try:
        prev_user = g.rev_user
        had_user_context = True
    except AttributeError:
        had_user_context = False

    g.rev_user = user
    try:
        yield
    finally:
        if autoflush:
            # Flushing here basically means creating the revision.
            db.session.flush()

        if had_user_context:
            g.rev_user = prev_user
        else:
            # If no user was specified before, keep it that way.
            del g.rev_user

