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

from kadi.lib.web import url_for
from kadi.modules.records.core import delete_record
from tests.utils import check_api_response


@pytest.mark.parametrize(
    "endpoint", ["select_tags", "select_licenses", "search_resources"]
)
def test_internal_endpoints(endpoint, client, user_session):
    """Test all internal endpoints."""
    with user_session():
        response = client.get(url_for(f"api.{endpoint}"))
        check_api_response(response)


def test_get_trash(api_client, dummy_access_token, dummy_record, user_context):
    """Test the "api.get_trash" endpoint."""
    with user_context():
        delete_record(dummy_record)
        response = api_client(dummy_access_token).get(url_for("api.get_trash"))
        data = response.get_json()

        check_api_response(response)
        assert len(data["items"]) == 1
        assert data["items"][0]["id"] == dummy_record.id


@pytest.mark.parametrize(
    "endpoint", ["index", "get_info", "get_resource_roles", "get_tags", "get_licenses"]
)
def test_public_endpoints(endpoint, api_client, dummy_access_token):
    """Test all remaining public endpoints."""
    response = api_client(dummy_access_token).get(url_for(f"api.{endpoint}"))
    check_api_response(response)
