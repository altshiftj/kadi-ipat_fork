from kadi.ext.db import db
from kadi.lib.db import generate_constraints, TimestampMixin
from kadi.lib.search.core import SearchableMixin
from kadi.lib.utils import SimpleReprMixin


class Collection(SimpleReprMixin, SearchableMixin, TimestampMixin, db.Model):
    class Meta:
        representation = ['id', 'user_id', 'identifier', 'state', 'visibility']

        search_index = ['identifier', 'title', 'plain_description',
                        'created_at', 'last_modified']

        revision = ['identifier', 'title', 'description', 'state',
                    'visibility', 'tags[name]']

        permissions = {
            'actions': [
                ('read', 'View this collection.'),
                ('update', 'Edit this collection.'),
                ('delete', 'Delete this collection.'),
                ('permissions', 'Manage permissions for this collection.'),
                ('link', 'Link this collection with other objects.'),
            ],
            'default_permissions': {
                'read': {'visibility': 'public'},
            },
            'roles': [
                ('member', ['read']),
                ('editor', ['read', 'update', 'link']),
                ('admin', ['read', 'update', 'link', 'permissions', 'delete']),
            ],
            'global_actions': [
                ('create', 'Create collections.'),
                ('read', 'View any collection.'),
                ('update', 'Edit any collection.'),
                ('delete', 'Delete any collection.'),
                ('permissions', 'Manage permissions for any collection.'),
                ('link', 'Link any collection with other objects.'),
            ]
        }

        constraints = {
            'identifier': {'length': {'max': 50}},
            'title': {'length': {'max': 150}},
            'description': {'length': {'max': 10000}},
            'state': {'values': ['active', 'deleted']},
            'visibility': {'values': ['private', 'public']},
        }

    __tablename__ = 'collection'
    __table_args__ = generate_constraints(Meta.constraints)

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
        back_populates='collections'
    )

    groups = db.relationship(
        'Group',
        secondary='group_collection',
        lazy='dynamic',
        back_populates='collections',
    )

    creator = db.relationship(
        'User',
        back_populates='collections',
    )

    tags = db.relationship(
        'Tag',
        secondary='collection_tag',
        lazy='dynamic',
        back_populates='collections',
    )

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

    def delete(self):
        self.state = 'deleted'

    def restore(self):
        self.state = 'active'


db.Table('collection_tag',
    db.Column(
        'collection_id',
        db.Integer,
        db.ForeignKey('collection.id'),
        primary_key=True,
    ),
    db.Column(
        'tag_id',
        db.Integer,
        db.ForeignKey('tag.id'),
        primary_key=True,
    ),
)
