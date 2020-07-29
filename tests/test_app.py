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
from flask_login import make_next_param

from kadi.lib.web import url_for
from tests.utils import check_view_response
from tests.utils import get_cookie


def test_session_cookie(client):
    """Test if the session cookie is set correctly."""
    client.get("/")

    session_cookie = get_cookie(client, current_app.config["SESSION_COOKIE_NAME"])
    assert session_cookie is not None


def test_next_param(client):
    """Test if the "next" parameter works correctly."""
    records_url = url_for("records.records")
    response = client.get(records_url)
    next_url = make_next_param(url_for("accounts.login"), records_url)

    check_view_response(response, status_code=302)
    assert response.location == url_for("accounts.login", next=next_url)
