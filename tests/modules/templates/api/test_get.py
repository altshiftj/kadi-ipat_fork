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

import kadi.lib.constants as const
from kadi.lib.web import url_for
from tests.utils import check_api_response


def _get_export_mimetype(export_type):
    if export_type == const.EXPORT_TYPE_SHACL:
        return f"{const.MIMETYPE_TTL}; charset=utf-8"

    return const.MIMETYPE_JSON


def test_select_templates(client, user_session):
    """Test the internal "api.select_templates" endpoint."""
    with user_session():
        response = client.get(url_for("api.select_templates"))
        check_api_response(response)


def test_get_templates(api_client, dummy_personal_token):
    """Test the "api.get_templates" endpoint."""
    response = api_client(dummy_personal_token).get(url_for("api.get_templates"))
    check_api_response(response)


def test_get_template_by_identifier(api_client, dummy_personal_token, dummy_template):
    """Test the "api.get_template_by_identifier" endpoint."""
    response = api_client(dummy_personal_token).get(
        url_for("api.get_template_by_identifier", identifier=dummy_template.identifier)
    )
    check_api_response(response)


def test_get_template_revision(api_client, dummy_personal_token, dummy_template):
    """Test the "api.get_template_revision" endpoint."""
    response = api_client(dummy_personal_token).get(
        url_for(
            "api.get_template_revision",
            template_id=dummy_template.id,
            revision_id=dummy_template.ordered_revisions.first().id,
        )
    )
    check_api_response(response)


@pytest.mark.parametrize("export_type", const.EXPORT_TYPES["template"])
def test_get_template_export(export_type, client, dummy_template, user_session):
    """Test the "api.get_template_export" endpoint."""
    with user_session():
        response = client.get(
            url_for(
                "api.get_template_export", id=dummy_template.id, export_type=export_type
            )
        )

        content_type = _get_export_mimetype(export_type)

        check_api_response(response, content_type=content_type)
        response.close()


@pytest.mark.parametrize(
    "endpoint",
    [
        "get_template",
        "get_template_user_roles",
        "get_template_group_roles",
        "get_template_revisions",
    ],
)
def test_get_template_endpoints(
    endpoint, api_client, dummy_personal_token, dummy_template
):
    """Test the remaining "api.get_template*" endpoints."""
    response = api_client(dummy_personal_token).get(
        url_for(f"api.{endpoint}", id=dummy_template.id)
    )
    check_api_response(response)
