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
from flask_login import make_next_param

CONTENT_TYPE = "text/html; charset=utf-8"


def _get_cookie(client, name):
    for cookie in client.cookie_jar:
        if cookie.name == name:
            return cookie

    return None


def test_homepage(app, client):
    response = client.get("/")

    assert response.status_code == 200
    assert response.content_type == CONTENT_TYPE


def test_error_page(client):
    response = client.get("/404")

    assert response.status_code == 404
    assert response.content_type == CONTENT_TYPE


def test_next_param(client):
    records_url = url_for("records.records")
    response = client.get(records_url)
    next_url = make_next_param(url_for("accounts.login"), records_url)

    assert response.status_code == 302
    assert response.location == url_for("accounts.login", next=next_url)
    assert response.content_type == CONTENT_TYPE


def test_session_cookie(app, client):
    client.get("/")
    session_cookie = _get_cookie(client, app.config["SESSION_COOKIE_NAME"])

    assert session_cookie is not None


def test_locale_cookie(app, client):
    default_locale = app.config["LOCALE_DEFAULT"]
    client.get("/", headers={"Accept-Language": default_locale})
    cookie = _get_cookie(client, "locale")

    assert cookie is not None
    assert cookie.value == default_locale

    for locale in app.config["LOCALES"]:
        client.get("/?locale={}".format(locale))
        cookie = _get_cookie(client, "locale")

        assert cookie is not None
        assert cookie.value == locale
