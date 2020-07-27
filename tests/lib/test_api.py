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

from kadi.lib.api.models import AccessToken
from kadi.lib.api.models import AccessTokenScope
from kadi.lib.web import url_for
from tests.utils import check_api_response


def test_api_access_token(api_client, dummy_access_token):
    """Test if personal access tokens work correctly."""
    endpoint = url_for("api.index")

    response = api_client().get(endpoint)
    check_api_response(response, status_code=404)

    response = api_client(dummy_access_token).get(endpoint)
    check_api_response(response)


def test_api_access_token_scope(api_client, db, dummy_user, new_access_token):
    """Test if scopes of personal access tokens work correctly."""
    token = new_access_token(dummy_user)
    access_token = AccessToken.filter_by_token(token)
    endpoint = url_for("api.get_users")

    # Check if a token with a wrong scope does not work. Has to be done manually, as
    # this scope is normally not valid.
    dummy_scope = AccessTokenScope.create(
        access_token=access_token, object="invalid", action="invalid"
    )
    access_token.scopes.append(dummy_scope)
    db.session.commit()

    response = api_client(token).get(endpoint)
    check_api_response(response, status_code=401)

    # Check if setting the scope explicitely works.
    token = new_access_token(dummy_user, scopes=["user.read"])
    access_token = AccessToken.filter_by_token(token)
    response = api_client(token).get(endpoint)

    check_api_response(response)
    assert access_token.scopes.count() > 0

    # Check if a token with full access (i.e. without scopes) works.
    token = new_access_token(dummy_user)

    response = api_client(token).get(endpoint)
    check_api_response(response)


def test_api_error_response(api_client, dummy_access_token):
    """Test if API error responses work correctly."""
    response = api_client(dummy_access_token).get("/api/404")
    data = response.get_json()

    check_api_response(response, status_code=404)
    assert "code" in data
    assert "message" in data
    assert "description" in data


def test_api_versioning(api_client, dummy_access_token):
    """Test if API versioning works correctly."""
    endpoint = url_for("api.index")

    response = api_client(dummy_access_token).get(url_for("api.index"))
    check_api_response(response)

    for version in current_app.config["API_VERSIONS"]:
        endpoint = url_for(f"api.index_v{version.replace('.', '_')}")

        response = api_client(dummy_access_token).get(endpoint)
        check_api_response(response)
