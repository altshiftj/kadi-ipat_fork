from flask_login import UserMixin
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.ext.hybrid import hybrid_property
from werkzeug.security import check_password_hash, generate_password_hash

import kadi.lib.constants as const
from kadi.ext.db import db
from kadi.lib.auth.jwt import decode_jwt, encode_jwt
from kadi.lib.db import generate_constraints, TimestampMixin
from kadi.lib.utils import SimpleReprMixin


class User(SimpleReprMixin, TimestampMixin, UserMixin, db.Model):
    """User model.

    Can have multiple identities associated all pointing to the same user.
    Every resources that a user 'owns' should be linked to this model.
    """

    class Meta:
        representation = ['id', 'new_user_id', 'latest_identity_id']

        permissions = {
            'global_actions': [
                ('read', 'View any user.'),
            ]
        }

        constraints = {
            'about': {'length': {'max': 10000}},
        }

    __tablename__ = 'user'
    __table_args__ = generate_constraints(Meta.constraints) + (
        # Defined separately so alembic does not struggle with the cyclic
        # reference.
        db.ForeignKeyConstraint(
            ['latest_identity_id'],
            ['identity.id'],
            use_alter=True,
        ),
    )

    id = db.Column(
        db.Integer,
        primary_key=True,
    )

    about = db.Column(
        db.Text,
        default='',
        nullable=False,
    )

    image_name = db.Column(
        UUID(as_uuid=True),
        nullable=True,
    )

    email_is_private = db.Column(
        db.Boolean,
        default=True,
        nullable=False,
    )

    new_user_id = db.Column(
        db.Integer,
        db.ForeignKey('user.id'),
        nullable=True,
    )

    latest_identity_id = db.Column(
        db.Integer,
        nullable=True,
    )

    new_user = db.relationship(
        'User',
        foreign_keys='User.new_user_id',
    )

    identity = db.relationship(
        'Identity',
        foreign_keys='User.latest_identity_id',
    )

    identities = db.relationship(
        'Identity',
        lazy='dynamic',
        foreign_keys='Identity.user_id',
        back_populates='user',
    )

    records = db.relationship(
        'Record',
        lazy='dynamic',
        back_populates='creator',
    )

    files = db.relationship(
        'File',
        lazy='dynamic',
        back_populates='creator',
    )

    collections = db.relationship(
        'Collection',
        lazy='dynamic',
        back_populates='creator',
    )

    groups = db.relationship(
        'Group',
        lazy='dynamic',
        back_populates='creator',
    )

    tasks = db.relationship(
        'Task',
        lazy='dynamic',
        back_populates='creator',
    )

    notifications = db.relationship(
        'Notification',
        lazy='dynamic',
        back_populates='user',
    )

    access_tokens = db.relationship(
        'AccessToken',
        lazy='dynamic',
        back_populates='user',
    )

    metadata_templates = db.relationship(
        'MetadataTemplate',
        lazy='dynamic',
        back_populates='creator',
    )

    revisions = db.relationship(
        'Revision',
        lazy='dynamic',
        back_populates='user',
    )

    permissions = db.relationship(
        'Permission',
        secondary='user_permission',
        lazy='dynamic',
        back_populates='users',
    )

    roles = db.relationship(
        'Role',
        secondary='user_role',
        lazy='dynamic',
        back_populates='users',
    )

    @property
    def needs_email_confirmation(self):
        from .providers.local import LocalProvider
        return (self.identity.type == 'local'
                and not self.identity.email_confirmed
                and LocalProvider.email_confirmation_required())

    @property
    def email_confirmed(self):
        return (not self.identity.type == 'local'
                or self.identity.email_confirmed)

    # Also available for anonymous users.
    @property
    def is_active(self):
        return not self.needs_email_confirmation

    @classmethod
    def create(cls):
        user = cls()
        db.session.add(user)
        return user

    def merge(self, user):
        update_dict = {'user_id': self.id}

        # Note: Will only trigger bulk ORM events.
        user.identities.update(update_dict)
        user.records.update(update_dict)
        user.files.update(update_dict)
        user.collections.update(update_dict)
        user.groups.update(update_dict)
        user.tasks.update(update_dict)
        user.notifications.update(update_dict)
        user.metadata_templates.update(update_dict)
        user.revisions.update(update_dict)

        for permission in user.permissions:
            if permission not in self.permissions:
                self.permissions.append(permission)
        user.permissions = []

        for role in user.roles:
            if role not in self.roles:
                self.roles.append(role)
        user.roles = []

        user.new_user_id = self.id


class Identity(SimpleReprMixin, TimestampMixin, db.Model):
    """Base identity model.

    Each subclass/specific identity needs at least a (unique) identifier, a
    title and an email column.
    """

    class Meta:
        representation = ['id', 'user_id', 'type']

    __tablename__ = 'identity'

    id = db.Column(
        db.Integer,
        primary_key=True,
    )

    user_id = db.Column(
        db.Integer,
        db.ForeignKey('user.id'),
        nullable=False,
    )

    type = db.Column(
        db.Text,
        nullable=False,
    )

    user = db.relationship(
        'User',
        foreign_keys='Identity.user_id',
        back_populates='identities',
    )

    __mapper_args__ = {
        'polymorphic_identity': 'identity',
        'polymorphic_on': type
    }


class LocalIdentity(Identity):
    """Identity model for local identities."""

    class Meta:
        representation = ['id', 'identifier']

        identity_type = {
            'type': 'local',
            'name': 'Local',
        }

        constraints = {
            'username': {'length': {'min': 3, 'max': 50}},
            'email': {'length': {'max': 256}},
            'displayname': {'length': {'max': 150}},
        }

    __tablename__ = 'local_identity'
    __table_args__ = generate_constraints(Meta.constraints)

    __mapper_args__ = {
        'polymorphic_identity': Meta.identity_type['type'],
    }

    id = db.Column(
        db.Integer,
        db.ForeignKey('identity.id'),
        primary_key=True,
    )

    username = db.Column(
        db.Text,
        index=True,
        unique=True,
        nullable=False,
    )

    email = db.Column(
        db.Text,
        nullable=False,
    )

    displayname = db.Column(
        db.Text,
        nullable=False,
    )

    password_hash = db.Column(
        db.Text,
        nullable=True,
    )

    email_confirmed = db.Column(
        db.Boolean,
        default=False,
        nullable=False,
    )

    @hybrid_property
    def identifier(self):
        return self.username

    @hybrid_property
    def title(self):
        return self.displayname

    @staticmethod
    def _verify_token(token, type):
        payload = decode_jwt(token)
        if payload is None or payload.get('type') != type:
            return None
        return payload

    @classmethod
    def verify_email_confirmation_token(cls, token):
        return cls._verify_token(token, 'email_confirmation')

    @classmethod
    def verify_password_reset_token(cls, token):
        return cls._verify_token(token, 'password_reset')

    @classmethod
    def create(cls, user=None, username=None, email=None, displayname=None,
               password=None):
        displayname = displayname if displayname is not None else username

        local_identity = cls(
            user=user,
            username=username,
            email=email,
            displayname=displayname,
        )

        local_identity.set_password(password)

        db.session.add(local_identity)
        return local_identity

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def get_email_confirmation_token(self, email=None):
        return encode_jwt(
            {
                'type': 'email_confirmation',
                'id': self.id,
                'email': email if email is not None else self.email,
            },
            expires_in=const.ONE_DAY,
        )

    def get_password_reset_token(self):
        return encode_jwt(
            {
                'type': 'password_reset',
                'id': self.id,
            },
            expires_in=const.ONE_DAY,
        )


class LDAPIdentity(Identity):
    """Identity model for LDAP identities."""

    class Meta:
        representation = ['id', 'identifier']

        identity_type = {
            'type': 'ldap',
            'name': 'LDAP',
        }

    __tablename__ = 'ldap_identity'
    __mapper_args__ = {
        'polymorphic_identity': Meta.identity_type['type'],
    }

    id = db.Column(
        db.Integer,
        db.ForeignKey('identity.id'),
        primary_key=True,
    )

    username = db.Column(
        db.Text,
        unique=True,
        nullable=False,
    )

    email = db.Column(
        db.Text,
        unique=True,
        nullable=False,
    )

    displayname = db.Column(
        db.Text,
        nullable=False,
    )

    @hybrid_property
    def identifier(self):
        return self.username

    @hybrid_property
    def title(self):
        return self.displayname

    @classmethod
    def create(cls, user=None, username=None, email=None, displayname=None):
        ldap_identity = cls(
            user=user,
            username=username,
            email=email,
            displayname=displayname,
        )

        db.session.add(ldap_identity)
        return ldap_identity


class ShibIdentity(Identity):
    """Identity model for Shibboleth identities."""

    class Meta:
        representation = ['id', 'identifier']

        identity_type = {
            'type': 'shib',
            'name': 'Shibboleth',
        }

    __tablename__ = 'shib_identity'
    __mapper_args__ = {
        'polymorphic_identity': Meta.identity_type['type'],
    }

    id = db.Column(
        db.Integer,
        db.ForeignKey('identity.id'),
        primary_key=True,
    )

    username = db.Column(
        db.Text,
        unique=True,
        nullable=False,
    )

    email = db.Column(
        db.Text,
        unique=True,
        nullable=False,
    )

    @hybrid_property
    def identifier(self):
        return self.username

    @hybrid_property
    def title(self):
        return self.username

    @classmethod
    def create(cls, user=None, username=None, email=None):
        shib_identity = cls(
            user=user,
            username=username,
            email=email,
        )

        db.session.add(shib_identity)
        return shib_identity


db.Table('user_permission',
    db.Column(
        'user_id',
        db.Integer,
        db.ForeignKey('user.id'),
        primary_key=True,
    ),
    db.Column(
        'permission_id',
        db.Integer,
        db.ForeignKey('permission.id'),
        primary_key=True,
    ),
)


db.Table('user_role',
    db.Column(
        'user_id',
        db.Integer,
        db.ForeignKey('user.id'),
        primary_key=True,
    ),
    db.Column(
        'role_id',
        db.Integer,
        db.ForeignKey('role.id'),
        primary_key=True,
    ),
)
