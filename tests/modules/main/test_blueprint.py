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

from tests.utils import check_api_response
from tests.utils import check_view_response
from tests.utils import get_cookie


def test_app_errorhandler(api_client, client):
    """Test if the error handler of the app works correctly."""
    response = client.get("/404")

    check_view_response(response, status_code=404)
    # Check for the talisman headers.
    assert "Content-Security-Policy" in response.headers

    response = api_client().get("/api/404")

    check_api_response(response, status_code=404)
    # Check for the talisman headers.
    assert "Content-Security-Policy" in response.headers


def test_after_app_request(client):
    """Test if the after_app_request handler works correctly."""
    default_locale = current_app.config["LOCALE_DEFAULT"]
    client.get("/", headers={"Accept-Language": default_locale})
    cookie = get_cookie(client, "locale")

    assert cookie is not None
    assert cookie.value == default_locale

    for locale in current_app.config["LOCALES"]:
        client.get("/?locale=" + locale)
        cookie = get_cookie(client, "locale")

        assert cookie is not None
        assert cookie.value == locale
