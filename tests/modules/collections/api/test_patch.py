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
from kadi.lib.web import url_for
from kadi.modules.permissions.utils import add_role
from tests.utils import check_api_response


def test_edit_collection(api_client, dummy_access_token, dummy_collection):
    """Test the "api.edit_collection" endpoint."""
    response = api_client(dummy_access_token).patch(
        url_for("api.edit_collection", id=dummy_collection.id),
        json={"identifier": "test"},
    )

    check_api_response(response)
    assert dummy_collection.identifier == "test"


def test_change_collection_user_role(
    api_client, dummy_access_token, dummy_collection, dummy_user, new_user
):
    """Test the "api.change_collection_user_role" endpoint."""
    user = new_user()
    add_role(user, "collection", dummy_collection.id, "member")
    new_role = "editor"

    response = api_client(dummy_access_token).patch(
        url_for(
            "api.change_collection_user_role",
            collection_id=dummy_collection.id,
            user_id=dummy_user.id,
        ),
        json={"role": {"name": new_role}},
    )
    check_api_response(response, status_code=409)

    response = api_client(dummy_access_token).patch(
        url_for(
            "api.change_collection_user_role",
            collection_id=dummy_collection.id,
            user_id=user.id,
        ),
        json={"role": {"name": new_role}},
    )

    check_api_response(response)
    assert (
        user.roles.filter_by(
            object="collection", object_id=dummy_collection.id, name=new_role
        ).first()
        is not None
    )


def test_change_collection_group_role(
    api_client, dummy_access_token, dummy_collection, dummy_group
):
    """Test the "api.change_collection_group_role" endpoint."""
    add_role(dummy_group, "collection", dummy_collection.id, "member")
    new_role = "editor"

    response = api_client(dummy_access_token).patch(
        url_for(
            "api.change_collection_group_role",
            collection_id=dummy_collection.id,
            group_id=dummy_group.id,
        ),
        json={"role": {"name": new_role}},
    )

    check_api_response(response)
    assert (
        dummy_group.roles.filter_by(
            object="collection", object_id=dummy_collection.id, name=new_role
        ).first()
        is not None
    )
