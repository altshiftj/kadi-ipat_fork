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
import os

import pytest
from flask import current_app

import kadi.lib.constants as const
from kadi.lib.web import url_for
from kadi.modules.collections.core import delete_collection
from kadi.modules.groups.core import delete_group
from kadi.modules.records.core import delete_record
from kadi.modules.sysadmin.utils import save_index_image
from kadi.modules.templates.core import delete_template
from tests.utils import check_api_response


def test_preview_index_image(monkeypatch, tmp_path, client, dummy_image, user_session):
    """Test the internal "api.preview_index_image" endpoint."""
    endpoint = url_for("api.preview_index_image")

    # Test with an image provided via an absolute file path.
    filepath = os.path.join(tmp_path, "index.jpg")
    monkeypatch.setitem(current_app.config, const.SYS_CONFIG_INDEX_IMAGE, filepath)

    with open(filepath, mode="wb") as f:
        f.write(dummy_image.getbuffer())

    with user_session():
        response = client.get(endpoint)
        check_api_response(response, content_type="image/jpeg")
        response.close()

    # Test with an image provided via global config item.
    save_index_image(dummy_image)

    with user_session():
        response = client.get(endpoint)
        check_api_response(response, content_type="image/jpeg")
        response.close()


@pytest.mark.parametrize("endpoint", ["quick_search", "select_tags", "select_licenses"])
def test_internal_endpoints(endpoint, client, user_session):
    """Test all remaining internal endpoints."""
    with user_session():
        response = client.get(url_for(f"api.{endpoint}"))
        check_api_response(response)


def test_get_trash(
    api_client,
    dummy_access_token,
    dummy_collection,
    dummy_group,
    dummy_record,
    dummy_template,
    dummy_user,
):
    """Test the "api.get_trash" endpoint."""
    delete_collection(dummy_collection, user=dummy_user)
    delete_group(dummy_group, user=dummy_user)
    delete_record(dummy_record, user=dummy_user)
    delete_template(dummy_template, user=dummy_user)

    response = api_client(dummy_access_token).get(url_for("api.get_trash"))
    resources = response.get_json()["items"]

    check_api_response(response)
    assert len(resources) == 4
    assert resources[0]["type"] == "template"
    assert resources[1]["type"] == "record"
    assert resources[2]["type"] == "group"
    assert resources[3]["type"] == "collection"


@pytest.mark.parametrize(
    "endpoint", ["index", "get_info", "get_resource_roles", "get_tags", "get_licenses"]
)
def test_public_endpoints(endpoint, api_client, dummy_access_token):
    """Test all remaining public endpoints."""
    response = api_client(dummy_access_token).get(url_for(f"api.{endpoint}"))
    check_api_response(response)
