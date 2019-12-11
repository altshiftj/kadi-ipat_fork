from sqlalchemy.dialects.postgresql import UUID

from kadi.ext.db import db
from kadi.lib.db import generate_constraints, TimestampMixin
from kadi.lib.search.core import SearchableMixin
from kadi.lib.utils import SimpleReprMixin


class Group(SimpleReprMixin, SearchableMixin, TimestampMixin, db.Model):
    class Meta:
        representation = ['id', 'user_id', 'identifier', 'state', 'visibility']

        search_index = ['identifier', 'title', 'plain_description',
                        'created_at', 'last_modified']

        revision = ['identifier', 'title', 'description', 'state',
                    'visibility']

        permissions = {
            'actions': [
                ('read', 'View this group.'),
                ('update', 'Edit this group.'),
                ('delete', 'Delete this group.'),
                ('members', 'Manage the members of this group.'),
                ('link', 'Link this group with other objects.'),
            ],
            'default_permissions': {
                'read': {'visibility': 'public'},
            },
            'roles': [
                ('member', ['read']),
                ('editor', ['read', 'update', 'link']),
                ('admin', ['read', 'update', 'link', 'members', 'delete']),
            ],
            'global_actions': [
                ('create', 'Create groups.'),
                ('read', 'View any group.'),
                ('update', 'Edit any group.'),
                ('delete', 'Delete any group.'),
                ('members', 'Manage members for any group.'),
                ('link', 'Link any group with other objects.'),
            ]
        }

        constraints = {
            'identifier': {'length': {'max': 50}},
            'title': {'length': {'max': 150}},
            'description': {'length': {'max': 10000}},
            'state': {'values': ['active', 'deleted']},
            'visibility': {'values': ['private', 'public']},
        }

    __tablename__ = 'group'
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

    image_name = db.Column(
        UUID(as_uuid=True),
        nullable=True,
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

    creator = db.relationship(
        'User',
        back_populates='groups',
    )

    records = db.relationship(
        'Record',
        secondary='group_record',
        lazy='dynamic',
        back_populates='groups',
    )

    collections = db.relationship(
        'Collection',
        secondary='group_collection',
        lazy='dynamic',
        back_populates='groups',
    )

    permissions = db.relationship(
        'Permission',
        secondary='group_permission',
        lazy='dynamic',
        back_populates='groups',
    )

    roles = db.relationship(
        'Role',
        secondary='group_role',
        lazy='dynamic',
        back_populates='groups',
    )

    @classmethod
    def create(cls, creator=None, identifier=None, title=None, description='',
               plain_description='', state='active', visibility='private'):
        group = cls(
            creator=creator,
            identifier=identifier,
            title=title,
            description=description,
            plain_description=plain_description,
            state=state,
            visibility=visibility,
        )

        db.session.add(group)
        return group

    def delete(self):
        self.state = 'deleted'

    def restore(self):
        self.state = 'active'


db.Table('group_permission',
    db.Column(
        'group_id',
        db.Integer,
        db.ForeignKey('group.id'),
        primary_key=True,
    ),
    db.Column(
        'permission_id',
        db.Integer,
        db.ForeignKey('permission.id'),
        primary_key=True,
    ),
)


db.Table('group_role',
    db.Column(
        'group_id',
        db.Integer,
        db.ForeignKey('group.id'),
        primary_key=True,
    ),
    db.Column(
        'role_id',
        db.Integer,
        db.ForeignKey('role.id'),
        primary_key=True,
    ),
)


db.Table('group_record',
    db.Column(
        'group_id',
        db.Integer,
        db.ForeignKey('group.id'),
        primary_key=True,
    ),
    db.Column(
        'record_id',
        db.Integer,
        db.ForeignKey('record.id'),
        primary_key=True,
    ),
)


db.Table('group_collection',
    db.Column(
        'group_id',
        db.Integer,
        db.ForeignKey('group.id'),
        primary_key=True,
    ),
    db.Column(
        'collection_id',
        db.Integer,
        db.ForeignKey('collection.id'),
        primary_key=True,
    ),
)
