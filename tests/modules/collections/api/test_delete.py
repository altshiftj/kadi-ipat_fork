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
from kadi.lib.resources.utils import add_link
from kadi.lib.web import url_for
from kadi.modules.permissions.utils import add_role
from tests.utils import check_api_response


def test_delete_collection(api_client, dummy_access_token, dummy_collection):
    """Test the "api.delete_collection" endpoint."""
    response = api_client(dummy_access_token).delete(
        url_for("api.delete_collection", id=dummy_collection.id)
    )

    check_api_response(response, status_code=204)
    assert dummy_collection.state == "deleted"


def test_remove_collection_record(
    api_client, dummy_access_token, dummy_collection, dummy_record, dummy_user
):
    """Test the "api.remove_collection_record" endpoint."""
    add_link(dummy_collection.records, dummy_record, user=dummy_user)

    response = api_client(dummy_access_token).delete(
        url_for(
            "api.remove_collection_record",
            collection_id=dummy_collection.id,
            record_id=dummy_record.id,
        )
    )

    check_api_response(response, status_code=204)
    assert not dummy_collection.records.all()


def test_remove_collection_group(
    api_client, dummy_access_token, dummy_collection, dummy_group, dummy_user
):
    """Test the "api.remove_collection_group" endpoint."""
    add_link(dummy_collection.groups, dummy_group, user=dummy_user)

    response = api_client(dummy_access_token).delete(
        url_for(
            "api.remove_collection_group",
            collection_id=dummy_collection.id,
            group_id=dummy_group.id,
        )
    )

    check_api_response(response, status_code=204)
    assert not dummy_collection.groups.all()


def test_remove_collection_user_role(
    api_client, dummy_access_token, dummy_collection, new_user, dummy_user
):
    """Test the "api.remove_collection_user_role" endpoint."""
    user = new_user()
    add_role(user, "collection", dummy_collection.id, "member")

    response = api_client(dummy_access_token).delete(
        url_for(
            "api.remove_collection_user_role",
            collection_id=dummy_collection.id,
            user_id=dummy_user.id,
        )
    )
    check_api_response(response, status_code=409)

    response = api_client(dummy_access_token).delete(
        url_for(
            "api.remove_collection_user_role",
            collection_id=dummy_collection.id,
            user_id=user.id,
        )
    )

    check_api_response(response, status_code=204)
    assert (
        user.roles.filter_by(object="collection", object_id=dummy_collection.id).first()
        is None
    )


def test_remove_collection_group_role(
    api_client, dummy_access_token, dummy_collection, dummy_group
):
    """Test the "api.remove_collection_group_role" endpoint."""
    add_role(dummy_group, "collection", dummy_collection.id, "member")

    response = api_client(dummy_access_token).delete(
        url_for(
            "api.remove_collection_group_role",
            collection_id=dummy_collection.id,
            group_id=dummy_group.id,
        )
    )

    check_api_response(response, status_code=204)
    assert (
        dummy_group.roles.filter_by(
            object="collection", object_id=dummy_collection.id
        ).first()
        is None
    )
