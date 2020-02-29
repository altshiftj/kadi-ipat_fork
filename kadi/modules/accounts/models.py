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


from flask import current_app
from flask_login import UserMixin
from sqlalchemy.dialects.postgresql import UUID
from werkzeug.security import check_password_hash, generate_password_hash

import kadi.lib.constants as const
from kadi.ext.db import db
from kadi.lib.db import generate_constraints, TimestampMixin
from kadi.lib.jwt import decode_jwt, encode_jwt
from kadi.lib.utils import SimpleReprMixin


class User(SimpleReprMixin, TimestampMixin, UserMixin, db.Model):
    """Model to represent users.

    In general, every resource that a user 'owns' should be linked to this
    model. Each user can also potentially have multiple identities associated
    with it, all pointing to the same user.
    """

    class Meta:
        """Container to store meta class attributes."""

        representation = ['id', 'new_user_id', 'latest_identity_id']
        """See :class:`.SimpleReprMixin`."""

        constraints = {
            'about': {'length': {'max': 10000}},
        }
        """See :func:`kadi.lib.db.generate_constraints`."""

    __tablename__ = 'user'
    __table_args__ = generate_constraints(Meta.constraints) + (
        # Defined here so alembic can resolve the cyclic reference.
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
    """The ID of the user, auto incremented."""

    about = db.Column(
        db.Text,
        default='',
        nullable=False,
    )
    """Additional personal information.

    Restricted to a maximum length of 10k characters.
    """

    image_name = db.Column(
        UUID(as_uuid=True),
        nullable=True,
    )
    """Optional name of a user's profile image.

    This name is used to build the local file path (inside ``UPLOADS_PATH``)
    where the actual image is stored.
    """

    email_is_private = db.Column(
        db.Boolean,
        default=True,
        nullable=False,
    )
    """Flag indicating wether a user's email address is private.

    A private email is only visible to the user themselves, while a public one
    is visible to every logged in user.
    """

    new_user_id = db.Column(
        db.Integer,
        db.ForeignKey('user.id'),
        nullable=True,
    )
    """Points to a new user ID when the user was merged with another one."""

    latest_identity_id = db.Column(
        db.Integer,
        nullable=True,
    )
    """Points to the ID of the latest identity the user logged in with."""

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

    workflows = db.relationship(
        'Workflow',
        lazy='dynamic',
        back_populates='creator',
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
        """Check if a user needs email confirmation.

        Note that ``False`` will also be returned if the
        :class:`.LocalProvider` is not registered in the application.
        """
        from .providers.local import LocalProvider
        return (not self.is_merged
                and self.identity.type == 'local'
                and not self.identity.email_confirmed
                and LocalProvider.email_confirmation_required())

    @property
    def email_confirmed(self):
        """Check if a user's email is confirmed."""
        return (not self.identity.type == 'local'
                or self.identity.email_confirmed)

    @property
    def is_merged(self):
        """Check if a user was merged."""
        return self.new_user_id is not None

    @property
    def is_active(self):
        """Check is a user is active.

        A user is active if their authentication provider is registerd, the
        user was not merged and does not need email confirmation. See also
        :attr:`is_merged` and :attr:`needs_email_confirmation`.
        """
        return (self.identity.type in current_app.config['AUTH_PROVIDERS']
                and not self.is_merged
                and not self.needs_email_confirmation)

    @classmethod
    def create(cls):
        """Create a new user and add it to the database session.

        :return: The new User object.
        """
        user = cls()
        db.session.add(user)
        return user

    def merge(self, user):
        """Merge two users together.

        Will change ownership of all identities, permissions and resources from
        the user to be merged to the current user and set the
        :attr:`User.new_user_id` of the user to be merged accordingly.

        :param user: The user to be merged into the current one.
        """
        update_dict = {'user_id': self.id}

        # Note that this will only trigger bulk ORM events.
        user.identities.update(update_dict)
        user.records.update(update_dict)
        user.files.update(update_dict)
        user.collections.update(update_dict)
        user.groups.update(update_dict)
        user.tasks.update(update_dict)
        user.notifications.update(update_dict)
        user.access_tokens.update(update_dict)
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
    """Model to represent base identities.

    This model uses its :attr:`type` column to specify different types of
    identities. Each specific identity (i.e. each subclass of this model) needs
    at least a unique username, a displayname and an email column.
    """

    class Meta:
        """Container to store meta class attributes."""

        representation = ['id', 'user_id', 'type']
        """See :class:`.SimpleReprMixin`."""

    __tablename__ = 'identity'

    id = db.Column(
        db.Integer,
        primary_key=True,
    )
    """The ID of the identity, auto incremented."""

    user_id = db.Column(
        db.Integer,
        db.ForeignKey('user.id'),
        nullable=False,
    )
    """The ID of the user the identity belongs to."""

    type = db.Column(
        db.Text,
        nullable=False,
    )
    """The identity type.

    Used by SQLAlchemy to distinguish between different identity types and to
    automatically select from the correct identity table using joined table
    inheritance.
    """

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
    """Model to represent local identities."""

    class Meta:
        """Container to store meta class attributes."""

        representation = ['id', 'username', 'email']
        """See :class:`.SimpleReprMixin`."""

        identity_type = {
            'type': 'local',
            'name': 'Local',
        }
        """The type and full name of the identity."""

        constraints = {
            'username': {'length': {'min': 3, 'max': 50}},
            'email': {'length': {'max': 256}},
            'displayname': {'length': {'max': 150}},
        }
        """See :func:`kadi.lib.db.generate_constraints`."""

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
    """The ID of the local identity and of the associated identity."""

    username = db.Column(
        db.Text,
        index=True,
        unique=True,
        nullable=False,
    )
    """Unique username.

    Restricted to a minimum length of 3 and a maximum length of 50 characters.
    """

    email = db.Column(
        db.Text,
        nullable=False,
    )
    """Email address.

    Restricted to a maximum length of 256 characters.
    """

    displayname = db.Column(
        db.Text,
        nullable=False,
    )
    """Display name.

    Restricted to a maximum length of 150 characters.
    """

    password_hash = db.Column(
        db.Text,
        nullable=True,
    )
    """Hashed password using PBKDF2 with SHA256 and a salt of 8 chars."""

    email_confirmed = db.Column(
        db.Boolean,
        default=False,
        nullable=False,
    )
    """Indicates whether the user's email has been confirmed or not."""

    @staticmethod
    def _decode_token(token, type):
        payload = decode_jwt(token)
        if payload is None or payload.get('type') != type:
            return None

        return payload

    @classmethod
    def decode_email_confirmation_token(cls, token):
        """Decode the given JWT of type 'email_confirmation'.

        :param token: The token to decode.
        :return: The tokens decoded payload or ``None`` if its type or the
            token itself is incorrect.
        """
        return cls._decode_token(token, 'email_confirmation')

    @classmethod
    def decode_password_reset_token(cls, token):
        """Decode the given JWT of type 'password_reset'.

        :param token: The token to decode.
        :return: The tokens decoded payload or ``None`` if its type or the
            token itself is incorrect.
        """
        return cls._decode_token(token, 'password_reset')

    @classmethod
    def create(cls, *, user, username, email, displayname, password):
        """Create a new local identity and add it to the database session.

        :param user: The user the identity should belong to.
        :param username: The identity's unique username.
        :param email: The identity's email.
        :param displayname: The identity's display name.
        :param password: The identity's password, which will be hashed securely
            before persisting.
        :return: The new LocalIdentity object.
        """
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
        """Set an identity's password.

        :param password: The password, which will be hashed securely before
            persisting.
        """
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        """Check if an identity's password matches the given password.

        The given password will be hashed and checked against the stored
        password hash.

        :param password: The password to check.
        :return: True if the passwords match, False otherwise.
        """
        return check_password_hash(self.password_hash, password)

    def get_email_confirmation_token(self, email=None):
        """Create a new JWT of type 'email_confirmation'.

        :param email: (optional) An email to include in the payload, which can
            be used to change an identity's email on confirmation. Defaults to
            the identity's current email.
        :return: The encoded token.
        """
        return encode_jwt(
            {
                'type': 'email_confirmation',
                'id': self.id,
                'email': email if email is not None else self.email,
            },
            expires_in=const.ONE_DAY,
        )

    def get_password_reset_token(self):
        """Create a new JWT of type 'password_reset'.

        :return: The encoded token.
        """
        return encode_jwt(
            {
                'type': 'password_reset',
                'id': self.id,
            },
            expires_in=const.ONE_DAY,
        )


class LDAPIdentity(Identity):
    """Model to represent LDAP identities."""

    class Meta:
        """Container to store meta class attributes."""

        representation = ['id', 'username', 'email']
        """See :class:`.SimpleReprMixin`."""

        identity_type = {
            'type': 'ldap',
            'name': 'LDAP',
        }
        """The type and full name of the identity."""

        constraints = {
            'displayname': {'length': {'max': 150}},
        }
        """See :func:`kadi.lib.db.generate_constraints`."""

    __tablename__ = 'ldap_identity'
    __table_args__ = generate_constraints(Meta.constraints)

    __mapper_args__ = {
        'polymorphic_identity': Meta.identity_type['type'],
    }

    id = db.Column(
        db.Integer,
        db.ForeignKey('identity.id'),
        primary_key=True,
    )
    """The ID of the LDAP identity and of the associated identity."""

    username = db.Column(
        db.Text,
        index=True,
        unique=True,
        nullable=False,
    )
    """Unique username."""

    email = db.Column(
        db.Text,
        nullable=False,
    )
    """Email address."""

    displayname = db.Column(
        db.Text,
        nullable=False,
    )
    """Display name.

    Restricted to a maximum length of 150 characters.
    """

    @classmethod
    def create(cls, *, user, username, email, displayname):
        """Create a new LDAP identity and add it to the database session.

        :param user: The user the identity should belong to.
        :param username: The identity's unique username.
        :param email: The identity's email.
        :param displayname: The identity's display name.
        :return: The new LDAPIdentity object.
        """
        ldap_identity = cls(
            user=user,
            username=username,
            email=email,
            displayname=displayname,
        )

        db.session.add(ldap_identity)
        return ldap_identity


class ShibIdentity(Identity):
    """Model to represent Shibboleth identities."""

    class Meta:
        """Container to store meta class attributes."""

        representation = ['id', 'username', 'email']
        """See :class:`.SimpleReprMixin`."""

        identity_type = {
            'type': 'shib',
            'name': 'Shibboleth',
        }
        """The type and full name of the identity."""

        constraints = {
            'displayname': {'length': {'max': 150}},
        }
        """See :func:`kadi.lib.db.generate_constraints`."""

    __tablename__ = 'shib_identity'
    __table_args__ = generate_constraints(Meta.constraints)

    __mapper_args__ = {
        'polymorphic_identity': Meta.identity_type['type'],
    }

    id = db.Column(
        db.Integer,
        db.ForeignKey('identity.id'),
        primary_key=True,
    )
    """The ID of the Shibboleth identity and of the associated identity."""

    username = db.Column(
        db.Text,
        index=True,
        unique=True,
        nullable=False,
    )
    """Unique username.

    Restricted to a maximum length of 150 characters.
    """

    email = db.Column(
        db.Text,
        nullable=False,
    )
    """Email address."""

    displayname = db.Column(
        db.Text,
        nullable=False,
    )
    """Display name."""

    @classmethod
    def create(cls, *, user, username, email, displayname):
        """Create a new Shibboleth identity and add it to the database session.

        :param user: The user the identity should belong to.
        :param username: The identity's unique username.
        :param email: The identity's email.
        :param displayname: The identity's display name.
        :return: The new ShibIdentity object.
        """
        shib_identity = cls(
            user=user,
            username=username,
            email=email,
            displayname=displayname,
        )

        db.session.add(shib_identity)
        return shib_identity


# Auxiliary table for fine-grained user permissions.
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


# Auxiliary table for user roles.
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
