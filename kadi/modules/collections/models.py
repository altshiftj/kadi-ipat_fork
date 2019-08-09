from kadi.ext.db import db
from kadi.lib.db import generate_constraints, TimestampMixin
from kadi.lib.search.search import SearchableMixin
from kadi.lib.utils import SimpleReprMixin

class Collection(SimpleReprMixin, SearchableMixin, TimestampMixin, db.Model):

    class Meta():
        representation = ['id', 'user_id', 'identifier', 'state', 'visibility']

        searchable = ['identifier', 'title', 'plain_description']

        constraints = {
            'identifier': {'length': {'max': 50}},
            'title': {'length': {'max': 150}},
            'description': {'length': {'max': 10000}},
            'state': {
                'length': {'max': 50},
                'values': ['active', 'deleted'],
            },
            'visibility': {
                'length': {'max': 50},
                'values': ['private', 'public'],
            },
        }

        actions = [
            ('read', 'View this collection.'),
            ('update', 'Edit this collection.'),
            ('delete', 'Delete this collection.'),
            ('permissions', 'Manage permissions for this collection.'),
            ('link', 'Link this collection with other objects.'),
        ]

        inherited_actions = [
            ('read', [('groups', 'read')]),
        ]

        default_permissions = {
            'read': {'visibility': 'public'},
        }

        roles = [
            ('member', ['read']),
            ('editor', ['read', 'update']),
            ('admin', ['read', 'update', 'delete', 'permissions', 'link']),
        ]

        global_actions = [
            ('create', 'Create collections.'),
            ('read', 'View any collection.'),
            ('update', 'Edit any collection.'),
            ('delete', 'Delete any collection.'),
            ('permissions', 'Manage permissions for any collection.'),
            ('link', 'Link any collection with other objects.'),
        ]

    __tablename__ = 'collection'
    __table_args__ = (
        generate_constraints(Meta.constraints)
    )

    id = db.Column(
        db.Integer,
        primary_key=True,
    )

    user_id = db.Column(
        db.Integer,
        db.ForeignKey('user.id'),
        nullable=False,
    )

    identifier = db.Column(
        db.Text,
        index=True,
        unique=True,
        nullable=False,
    )

    title = db.Column(
        db.Text,
        nullable=False,
    )

    description = db.Column(
        db.Text,
        default='',
        nullable=False,
    )

    plain_description = db.Column(
        db.Text,
        default='',
        nullable=False,
    )

    state = db.Column(
        db.Text,
        default='active',
        index=True,
        nullable=False,
    )

    visibility = db.Column(
        db.Text,
        default='private',
        index=True,
        nullable=False,
    )

    records = db.relationship(
        'Record',
        secondary='record_collection',
        lazy='dynamic',
    )

    groups = db.relationship(
        'Group',
        secondary='group_collection',
        lazy='dynamic',
    )

    creator = db.relationship('User')

    @classmethod
    def create(cls, creator=None, identifier=None, title=None, description='',
               plain_description='', state='active', visibility='private'):
        collection = cls(
            creator=creator,
            identifier=identifier,
            title=title,
            description=description,
            plain_description=plain_description,
            state=state,
            visibility=visibility,
        )

        db.session.add(collection)
        return collection
