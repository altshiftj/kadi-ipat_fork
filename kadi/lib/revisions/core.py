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


from flask import g
from flask_login import current_user
from sqlalchemy.dialects.postgresql import JSONB

from kadi.ext.db import db
from kadi.lib.conversion import to_primitive_type
from kadi.lib.db import (
    get_class_by_tablename,
    get_column_type,
    is_many_relationship,
)
from kadi.lib.flask import get_proxied_object
from kadi.lib.utils import rgetattr, SimpleReprMixin

from .models import Revision
from .utils import get_revision_columns


def create_revision(obj, transaction_type):
    """Create a new revision for a given object.

    The object needs to be initialized first using :func:`setup_revisions`.
    Relationships will be handled the following: If it is a simple relationship
    (i.e. no collection), a single JSON object will be used to store the
    desired columns, where non-primitive types will be saved using their string
    representation. For many-relationships an array of JSON objects will be
    used instead, which will be sorted by the IDs of the objects.

    The user that created the revision can be set using
    :func:`kadi.lib.revisions.utils.revision_context`. If no user has been
    specified this way, the current user will be used instead. If there is no
    current, authenticated user, no revision will be created.

    :param obj: The object to create a new revision for.
    :param transaction_type: See :attr:`.Revision.transaction_type`.
    """
    try:
        # This way a different user (or none) than the current one (if one
        # exists at all) can be specified elsewhere.
        user = g.rev_user
    except AttributeError:
        user = get_proxied_object(current_user)
        user = user if user is not None and user.is_authenticated else None

    if not user:
        return

    cols, rels = get_revision_columns(obj.__class__)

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
        # session may be flushing already.
        with db.session.no_autoflush:
            if is_many_relationship(obj.__class__, rel):
                # For many-relationships, use a list of dictionaries.
                results = []

                # Always order by id to get predictable results.
                for rel_obj in rel_objs.order_by('id'):
                    values = {}

                    for attr in attrs:
                        values[attr] = to_primitive_type(
                            getattr(rel_obj, attr))

                    results.append(values)
            else:
                # Otherwise we use a single dictionary.
                results = {}
                for attr in attrs:
                    results[attr] = to_primitive_type(getattr(rel_objs, attr))

            setattr(object_revision, rel, results)

    db.session.add(object_revision)


def _register_revision_listener(model):
    cols, rels = get_revision_columns(model)
    rel_keys = [rel[0] for rel in rels]

    # The 'after_flush' event is the only one suitable for this task. However,
    # if multiple flushes are issued before a commit, multiple revisions will
    # be created, so 'no_autoflush' needs to be used where appropriate.
    @db.event.listens_for(db.session, 'after_flush', propagate=True)
    def _after_flush(session, flush_context):
        for obj in session.new:
            if isinstance(obj, model):
                create_revision(obj, 'create')

        for obj in session.deleted:
            if isinstance(obj, model):
                create_revision(obj, 'delete')

        for obj in session.dirty:
            if (isinstance(obj, model)
                    and session.is_modified(obj, include_collections=True)):
                state = db.inspect(obj)

                for attr in state.attrs:
                    history = attr.load_history()

                    # Only create revisions for relevant changes.
                    if (history.has_changes() and (attr.key in cols
                            or attr.key in rel_keys)):
                        create_revision(obj, 'update')
                        break


def _make_revision_model(model, classname, tablename):
    cols, rels = get_revision_columns(model)
    model_tablename = model.__tablename__

    class_dict = {
        '__tablename__': tablename,

        'Meta': type('Meta', (), {
            'representation': (['revision_id', model_tablename + '_id']
                               + cols),
        }),

        '_model_class': model,

        'id': db.Column(
            db.Integer,
            primary_key=True,
        ),

        model_tablename + '_id': db.Column(
            get_column_type(model, 'id'),
            db.ForeignKey(model_tablename + '.id'),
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

        model_tablename: db.relationship(model.__name__),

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
            # list for many-relationships.
            class_dict[rel[0]] = db.Column(
                JSONB,
                nullable=True,
            )

    return type(classname, (SimpleReprMixin, db.Model), class_dict)


def _setup_revisions(model, class_suffix='Revision', table_suffix='revision'):
    classname = model.__name__ + class_suffix
    tablename = '{}_{}'.format(model.__tablename__, table_suffix)

    # Stops SQLAlchemy from complaining on server reload.
    if db.metadata.tables.get(tablename) is not None:
        return

    revision_model = _make_revision_model(model, classname, tablename)
    _register_revision_listener(model)

    model._revision_class = revision_model
    model.revisions = db.relationship(revision_model, lazy='dynamic')


def setup_revisions():
    """Setup revisioning for all models that support it.

    The columns to store revisions of have to be specified in a
    ``Meta.revision`` attribute of each model. It should be a list of strings
    specifying the attribute names.

    **Example:**

    .. code-block:: python3

        class Foo:
            class Meta:
                revision = ['bar', 'baz[foo, bar]']

    The columns can either be simple columns, like the first value in the list,
    or relationships like the second value. For the latter, all columns of the
    relationship that should be included in the revision need to be specified
    in square brackets, separated by commas.

    For each model, a new model class for the revisions will be created
    dynamically, linked to the original model class and to :class:`.Revision`.
    The revision model class will also be stored on the original model as
    ``_revision_class``.

    To automatically create new revisions on changes, a listener will also be
    registered. Note that this listener will get triggered after the database
    session is flushed, which generally happens automatically whenever needed
    (e.g. right before a commit or when loading relationships) since
    Flask-SQLAlchemy sets ``autoflush`` to ``True`` in the session object for
    convenience. In cases where this behaviour is not desired (e.g. multiple
    changes should be reflected in a single revision, but a flush is issued
    inbetween those changes before actually committing), the 'no_autoflush'
    context manager can be used.

    **Example:**

    .. code-block:: python3

        with db.session.no_autoflush:
            pass
    """

    # Make a copy, since the dictionary might get modified while iterating.
    tablenames = list(db.metadata.tables.keys())

    for tablename in tablenames:
        model = get_class_by_tablename(tablename)

        if rgetattr(model, 'Meta.revision', None) is not None:
            _setup_revisions(model)
