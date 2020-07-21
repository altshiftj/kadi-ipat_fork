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
from kadi.lib.api.models import AccessToken
from kadi.lib.api.models import AccessTokenScope
from kadi.lib.web import url_for


def test_api_access_token(api_client, dummy_access_token):
    """Test if personal access tokens work correctly."""
    response = api_client().get("/api")

    assert response.status_code == 404
    assert response.content_type == "application/json"

    response = api_client(dummy_access_token).get("/api")

    assert response.status_code == 200
    assert response.content_type == "application/json"


def test_api_access_token_scope(api_client, db, dummy_user, new_access_token):
    """Test if scopes of personal access tokens work correctly."""
    token = new_access_token(dummy_user)
    access_token = AccessToken.filter_by_token(token)

    # Check if a token with a wrong scope does not work. Has to be done manually, as
    # this scope is normally not valid.
    dummy_scope = AccessTokenScope.create(
        access_token=access_token, object="invalid", action="invalid"
    )
    access_token.scopes.append(dummy_scope)
    db.session.commit()

    response = api_client(token).get(url_for("api.get_users"))

    assert response.status_code == 401
    assert response.content_type == "application/json"

    # Check if setting the scope explicitely works.
    token = new_access_token(dummy_user, scopes=["user.read"])
    access_token = AccessToken.filter_by_token(token)
    response = api_client(token).get(url_for("api.get_users"))

    assert access_token.scopes.count() > 0
    assert response.status_code == 200
    assert response.content_type == "application/json"

    # Check if a token with full access (i.e. without scopes) works.
    token = new_access_token(dummy_user)
    response = api_client(token).get(url_for("api.get_users"))

    assert response.status_code == 200
    assert response.content_type == "application/json"


def test_api_error_response(api_client, dummy_access_token):
    """Test if API error responses work correctly."""
    response = api_client(dummy_access_token).get("/api/404")
    data = response.get_json()

    assert response.status_code == 404
    assert response.content_type == "application/json"
    assert "code" in data
    assert "message" in data
    assert "description" in data
