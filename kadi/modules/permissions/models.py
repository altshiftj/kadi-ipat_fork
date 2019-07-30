from sqlalchemy import UniqueConstraint
from sqlalchemy.schema import CheckConstraint
from sqlalchemy.orm import validates

from kadi.ext.db import db
from kadi.lib.db import composite_index, generate_constraints
from kadi.lib.utils import SimpleReprMixin

class Permission(SimpleReprMixin, db.Model):
    """Fine-grained permissions."""

    class Meta():
        representation = ['id', 'action', 'object', 'object_id']

        constraints = {
            'action': {'length': {'max': 50}},
            'object': {'object': {'max': 50}},
        }

    __tablename__ = 'permission'
    __table_args__ = (
        generate_constraints(Meta.constraints) + (
            composite_index('action', 'object'),
            UniqueConstraint(
                'action',
                'object',
                'object_id',
                name='uq_permission_action_object_object_id',
            ),
        )
    )

    id = db.Column(
        db.Integer,
        primary_key=True,
    )

    action = db.Column(
        db.Text,
        nullable=False,
    )

    object = db.Column(
        db.Text,
        nullable=False,
    )

    object_id = db.Column(
        db.Integer,
        nullable=True,
    )
    """If not set, the permission counts for all object instances."""

    users = db.relationship(
        'User',
        secondary='user_permission',
        lazy='dynamic',
    )

    groups = db.relationship(
        'Group',
        secondary='group_permission',
        lazy='dynamic',
    )

    def __str__(self):
        return '{}({}, {}{})'.format(
            self.__class__.__name__,
            self.action,
            self.object,
            ', ' + str(self.object_id) if self.object_id else '',
        )

    @classmethod
    def create(cls, action=None, object=None, object_id=None):
        permission = cls(
            action=action,
            object=object,
            object_id=object_id,
        )

        db.session.add(permission)
        return permission

class Role(SimpleReprMixin, db.Model):
    """A collection of multiple permissions."""

    class Meta():
        representation = ['id', 'name', 'object', 'object_id']

        constraints = {
            'action': {'name': {'max': 50}},
        }

    __tablename__ = 'role'
    __table_args__ = (
        generate_constraints(Meta.constraints) + (
            CheckConstraint('(object IS NULL AND object_id IS NULL) OR'
                            ' (object IS NOT NULL AND object_id IS NOT NULL)',
                            name='ck_system_role'),
            composite_index('object', 'object_id'),
            UniqueConstraint(
                'name',
                'object',
                'object_id',
                name='uq_role_name_object_object_id',
            ),
        )
    )

    id = db.Column(
        db.Integer,
        primary_key=True,
    )

    name = db.Column(
        db.Text,
        nullable=False,
    )

    object = db.Column(
        db.Text,
        nullable=True,
    )
    """If not set, the role is a system role which can contain permissions
       spanning multiple object types and instances. The object_id has to be
       None as well in this case.
    """

    object_id = db.Column(
        db.Integer,
        nullable=True,
    )

    permissions = db.relationship(
        'Permission',
        secondary='role_permission',
        lazy='dynamic',
    )

    users = db.relationship(
        'User',
        secondary='user_role',
        lazy='dynamic',
    )

    groups = db.relationship(
        'Group',
        secondary='group_role',
        lazy='dynamic',
    )

    def __str__(self):
        return '{}({}{}{})'.format(
            self.__class__.__name__,
            self.name,
            ', ' + self.object if self.object else '',
            ', ' + str(self.object_id) if self.object_id else '',
        )

    @validates('permissions')
    def validate_permission(self, key, permission):
        if self.object:
            assert (permission.object == self.object
                and permission.object_id == self.object_id)
        return permission

    @classmethod
    def create(cls, name=None, object=None, object_id=None):
        role = cls(
            name=name,
            object=object,
            object_id=object_id,
        )

        db.session.add(role)
        return role

role_permission = db.Table('role_permission',
    db.Column(
        'role_id',
        db.Integer,
        db.ForeignKey('role.id'),
        primary_key=True,
    ),
    db.Column(
        'permission_id',
        db.Integer,
        db.ForeignKey('permission.id'),
        primary_key=True,
    ),
)
