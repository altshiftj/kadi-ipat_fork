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
import pytest
from flask import current_app

from kadi.lib.db import get_class_by_tablename
from kadi.lib.web import make_next_url
from kadi.lib.web import url_for
from kadi.modules.permissions.core import get_permitted_objects
from kadi.modules.permissions.core import has_permission
from kadi.modules.permissions.utils import add_role
from kadi.modules.permissions.utils import remove_role
from tests.utils import check_api_response
from tests.utils import check_view_response

DUMMY_RESOURCE_FIXTURES = [
    "dummy_record",
    "dummy_collection",
    "dummy_group",
    "dummy_template",
]


SUBJECT_FACTORY_FIXTURES = ["new_user", "new_group"]


def test_system_role_permissions(new_user):
    """Test the permissions of system roles."""
    for role_name, permissions in current_app.config["SYSTEM_ROLES"].items():
        user = new_user(system_role=role_name)

        # Check if the user has only the correct global permissions.
        for object_name, global_actions in permissions.items():
            model = get_class_by_tablename(object_name)
            permissions = model.Meta.permissions

            for action, _ in permissions["global_actions"]:
                user_has_permission = has_permission(user, action, object_name, None)

                if action in global_actions:
                    assert user_has_permission
                else:
                    assert not user_has_permission


@pytest.mark.parametrize("fixture", DUMMY_RESOURCE_FIXTURES)
def test_default_resource_creator_permissions(fixture, getfixture, dummy_user):
    """Test the default permissions of created resources."""
    resource = getfixture(fixture)
    object_name = resource.__class__.__tablename__
    permissions = resource.__class__.Meta.permissions

    # Check if the creator has permissions (or a suitable role) allowing him to perform
    # any action.
    for action, _ in permissions["actions"]:
        creator_has_permission = has_permission(
            dummy_user, action, object_name, resource.id
        )
        permitted_objects = get_permitted_objects(dummy_user, action, object_name)

        assert creator_has_permission
        assert resource in permitted_objects


@pytest.mark.parametrize("resource_fixture", DUMMY_RESOURCE_FIXTURES)
@pytest.mark.parametrize("subject_factory_fixture", SUBJECT_FACTORY_FIXTURES)
def test_resource_user_role_permissions(
    resource_fixture, subject_factory_fixture, getfixture, new_user
):
    """Test the permissions of permitted subjects."""
    resource = getfixture(resource_fixture)
    object_name = resource.__class__.__tablename__
    permissions = resource.__class__.Meta.permissions

    subject = getfixture(subject_factory_fixture)()

    for role_name, role_actions in permissions["roles"]:
        add_role(subject, object_name, resource.id, role_name)

        # Check if the role grants only the correct permissions.
        for action, _ in permissions["actions"]:
            subject_has_permission = has_permission(
                subject, action, object_name, resource.id
            )
            permitted_objects = get_permitted_objects(subject, action, object_name)

            if action in role_actions:
                assert subject_has_permission
                assert resource in permitted_objects
            else:
                assert not subject_has_permission
                assert resource not in permitted_objects

        remove_role(subject, object_name, resource.id)


@pytest.mark.parametrize("resource_fixture", DUMMY_RESOURCE_FIXTURES)
@pytest.mark.parametrize("subject_factory_fixture", SUBJECT_FACTORY_FIXTURES)
def test_default_permissions(
    resource_fixture, subject_factory_fixture, getfixture, new_user
):
    """Test the default permissions of resources."""
    resource = getfixture(resource_fixture)
    object_name = resource.__class__.__tablename__
    permissions = resource.__class__.Meta.permissions

    subject = getfixture(subject_factory_fixture)()

    default_permissions = permissions.get("default_permissions", {})
    for default_action, attrs in default_permissions.items():
        # Check if only the correct permissions are granted if the corresponding
        # attribute values are set.
        for attr, value in attrs.items():
            prev_value = getattr(resource, attr)
            setattr(resource, attr, value)

            for action, _ in permissions["actions"]:
                subject_has_permission = has_permission(
                    subject, action, object_name, resource.id
                )

                permitted_objects = get_permitted_objects(subject, action, object_name)

                # Unfortunately we have to assume the default values of the dummy
                # resources do not already grant the tested permissions.
                if default_action == action:
                    assert subject_has_permission
                    assert resource in permitted_objects
                else:
                    assert not subject_has_permission
                    assert resource not in permitted_objects

            setattr(resource, attr, prev_value)


def test_permission_required_api(
    api_client, dummy_access_token, dummy_record, new_access_token, new_user
):
    """Test the "permission_required" decorator for API requests."""
    user = new_user()
    token = new_access_token(user=user)

    # Unauthorized request.
    response = api_client().get(url_for("api.get_record", id=dummy_record.id))
    check_api_response(response, status_code=401)

    # Unpermitted request.
    response = api_client(token).get(url_for("api.get_record", id=dummy_record.id))
    check_api_response(response, status_code=403)

    # Permitted request.
    add_role(user, "record", dummy_record.id, "member")

    response = api_client(token).get(url_for("api.get_record", id=dummy_record.id))
    check_api_response(response)

    # Invalid object ID.
    response = api_client(token).get(url_for("api.get_record", id=dummy_record.id + 1))
    check_api_response(response, status_code=404)


def test_permission_required_views(client, dummy_record, new_user, user_session):
    """Test the "permission_required" decorator for non-API requests."""
    username = password = "test"
    user = new_user(username=username, password=password)

    # Unauthorized request.
    endpoint = url_for("records.view_record", id=dummy_record.id)
    response = client.get(endpoint)

    check_view_response(response, status_code=302)
    assert response.location == make_next_url(endpoint)

    with user_session(username=username, password=password):
        # Unpermitted request.
        response = client.get(url_for("records.view_record", id=dummy_record.id))
        check_view_response(response, status_code=403)

        # Permitted request.
        add_role(user, "record", dummy_record.id, "member")

        response = client.get(url_for("records.view_record", id=dummy_record.id))
        check_view_response(response)

        # Invalid object ID.
        response = client.get(url_for("records.view_record", id=dummy_record.id + 1))
        check_view_response(response, status_code=404)
