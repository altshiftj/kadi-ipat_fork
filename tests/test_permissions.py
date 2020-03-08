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


# pylint: disable=missing-function-docstring


import pytest

from kadi.ext.db import db
from kadi.lib.db import get_class_by_tablename
from kadi.modules.accounts.models import User
from kadi.modules.collections.core import create_collection
from kadi.modules.collections.models import Collection
from kadi.modules.groups.core import create_group
from kadi.modules.groups.models import Group
from kadi.modules.permissions.core import has_permission, get_permitted_objects
from kadi.modules.permissions.models import Role
from kadi.modules.permissions.utils import (
    add_role,
    remove_role,
    setup_system_role,
)
from kadi.modules.records.core import create_record
from kadi.modules.records.models import Record


MODELS = [
    (Collection, create_collection),
    (Group, create_group),
    (Record, create_record),
]


def test_system_role_permissions(app):
    system_roles = app.config['SYSTEM_ROLES']

    for role_name in system_roles:
        setup_system_role(role_name)

    user = User.create()
    db.session.commit()

    for role_name in system_roles:
        role = Role.query \
            .filter_by(name=role_name, object=None, object_id=None) \
            .first()

        # Check if the system role exists.
        assert role is not None

        user.roles.append(role)
        db.session.commit()

        # Check if the user has only the correct global permissions.
        for object_name, global_actions in system_roles[role_name].items():
            model = get_class_by_tablename(object_name)
            permissions = model.Meta.permissions

            for action, _ in permissions['global_actions']:
                user_has_permission = has_permission(
                    user,
                    action,
                    object_name,
                    None,
                )

                if action in global_actions:
                    assert user_has_permission
                else:
                    assert not user_has_permission

        user.roles.remove(role)
        db.session.commit()


@pytest.mark.parametrize('model,factory', MODELS)
def test_default_resource_creator_permissions(app, new_resource, model,
                                              factory):
    object_name = model.__tablename__
    permissions = model.Meta.permissions

    creator = User.create()
    resource = new_resource(factory, creator)
    db.session.commit()

    # Check if the creator has permissions (or a suitable role) allowing him to
    # perform any action.
    for action, _ in permissions['actions']:
        creator_has_permission = has_permission(
            creator,
            action,
            object_name,
            resource.id,
        )

        permitted_objects = get_permitted_objects(
            creator,
            action,
            object_name,
        )

        assert creator_has_permission
        assert resource in permitted_objects


@pytest.mark.parametrize('model,factory', MODELS)
def test_resource_user_role_permissions(app, new_resource, model, factory):
    object_name = model.__tablename__
    permissions = model.Meta.permissions

    creator = User.create()
    user = User.create()
    resource = new_resource(factory, creator)
    db.session.commit()

    for role_name, role_actions in permissions['roles']:
        add_role(user, object_name, resource.id, role_name)

        # Check if the role grants only the correct permissions.
        for action, _ in permissions['actions']:
            user_has_permission = has_permission(
                user,
                action,
                object_name,
                resource.id,
            )

            permitted_objects = get_permitted_objects(
                user,
                action,
                object_name,
            )

            if action in role_actions:
                assert user_has_permission
                assert resource in permitted_objects
            else:
                assert not user_has_permission
                assert resource not in permitted_objects

        remove_role(user, object_name, resource.id)

        # Check if all permissions are revoked.
        for action, _ in permissions['actions']:
            user_has_permission = has_permission(
                user,
                action,
                object_name,
                resource.id,
            )

            permitted_objects = get_permitted_objects(
                user,
                action,
                object_name,
            )

            assert not user_has_permission
            assert resource not in permitted_objects


@pytest.mark.parametrize('model,factory', MODELS)
def test_default_permissions(app, new_resource, model, factory):
    object_name = model.__tablename__
    permissions = model.Meta.permissions

    creator = User.create()
    user = User.create()
    db.session.commit()

    default_permissions = permissions.get('default_permissions', {})
    for default_action, attrs in default_permissions.items():
        # Check if only the correct permissions are granted if the correct
        # attribute values are set.
        for attr, value in attrs.items():
            resource = new_resource(factory, creator, **{attr: value})
            db.session.commit()

            for action, _ in permissions['actions']:
                user_has_permission = has_permission(
                    user,
                    action,
                    object_name,
                    resource.id,
                )

                permitted_objects = get_permitted_objects(
                    user,
                    action,
                    object_name,
                )

                if default_action == action:
                    assert user_has_permission
                    assert resource in permitted_objects
                else:
                    assert not user_has_permission
                    assert resource not in permitted_objects
