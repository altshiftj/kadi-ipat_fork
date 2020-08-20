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
from flask_login import current_user

from kadi.lib.web import url_for
from tests.utils import check_api_response
from tests.utils import check_view_response


def test_before_app_request_session(monkeypatch, client, user_session):
    """Test the before_app_request handler using a session."""

    # Check if an unconfirmed email is handled correctly.
    monkeypatch.setitem(
        current_app.config["AUTH_PROVIDERS"]["local"],
        "email_confirmation_required",
        True,
    )

    endpoint = url_for("main.index")

    with user_session():
        response = client.get(url_for("accounts.request_email_confirmation"))
        check_view_response(response)

        response = client.get(endpoint)

        check_view_response(response, status_code=302)
        assert response.location == url_for(
            "accounts.request_email_confirmation", _external=True
        )

    # Check if an inactive identity provider is handled correctly.
    with user_session():
        monkeypatch.delitem(current_app.config["AUTH_PROVIDERS"], "local")

        response = client.get(endpoint)

        check_view_response(response, status_code=302)
        assert response.location == url_for("main.index", _external=True)
        assert not current_user.is_authenticated


def test_before_app_request_api(monkeypatch, api_client, dummy_access_token):
    """Test the before_app_request handler using a personal API access token."""

    # Check if an unconfirmed email is handled correctly.
    monkeypatch.setitem(
        current_app.config["AUTH_PROVIDERS"]["local"],
        "email_confirmation_required",
        True,
    )

    endpoint = url_for("api.index")

    response = api_client(dummy_access_token).get(endpoint)
    check_api_response(response, status_code=401)

    # Check if an inactive identity provider is handled correctly.
    monkeypatch.delitem(current_app.config["AUTH_PROVIDERS"], "local")

    response = api_client(dummy_access_token).get(endpoint)
    check_api_response(response, status_code=401)
