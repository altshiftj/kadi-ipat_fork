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
from flask import url_for

from kadi.lib.api.models import AccessToken
from kadi.lib.api.models import AccessTokenScope
from kadi.modules.accounts.api.v1_0.get import get_user


CONTENT_TYPE = "application/json"


def test_api_access_token(api_client, new_access_token, new_user):
    response = api_client().get("/api")

    # Check that access is denied when not using a token.
    assert response.status_code == 404
    assert response.content_type == CONTENT_TYPE

    user = new_user()
    token = new_access_token(user)

    response = api_client(token).get("/api")

    assert response.status_code == 200
    assert response.content_type == CONTENT_TYPE


def test_api_access_token_scope(api_client, db, new_access_token, new_user):
    user = new_user()
    token = new_access_token(user)

    acces_token = AccessToken.filter_by_token(token)

    # Has to be done manually, as this scope is normally not valid.
    dummy_scope = AccessTokenScope.create(
        access_token=acces_token, object="test", action="test"
    )
    acces_token.scopes.append(dummy_scope)
    db.session.commit()

    response = api_client(token).get(url_for("api.get_user", id=user.id))

    # Check that a token with a wrong scope does not work.
    assert response.status_code == 401
    assert response.content_type == CONTENT_TYPE

    # Still better than hard coding the scopes.
    token = new_access_token(user, scopes=get_user._apidoc["scopes_required"]["scopes"])

    response = api_client(token).get(url_for("api.get_user", id=user.id))

    # Check that setting the scope explicitely works.
    assert response.status_code == 200
    assert response.content_type == CONTENT_TYPE
    assert response.get_json()["id"] == user.id

    token = new_access_token(user)

    response = api_client(token).get(url_for("api.get_user", id=user.id))

    # Check that a token with full access works.
    assert response.status_code == 200
    assert response.content_type == CONTENT_TYPE
    assert response.get_json()["id"] == user.id


def test_api_error_response(api_client, new_access_token, new_user):
    user = new_user()
    token = new_access_token(user)

    response = api_client(token).get("/api/404")

    assert response.status_code == 404
    assert response.content_type == CONTENT_TYPE
