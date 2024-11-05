# Copyright 2022 Karlsruhe Institute of Technology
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
from flask import json
from werkzeug.datastructures import MultiDict

import kadi.lib.constants as const
from kadi.lib.forms import BaseForm
from kadi.modules.settings.forms import HomeLayoutField
from kadi.modules.settings.forms import OrcidField
from kadi.modules.settings.forms import RedirectURIsField
from kadi.modules.settings.forms import ScopesField


@pytest.mark.parametrize(
    "data,is_valid,result",
    [
        (None, True, None),
        ({"test": ""}, True, None),
        ({"test": "test"}, False, None),
        ({"test": "1234-1234-1234-1234"}, False, None),
        ({"test": " 0000-0002-3860-1376 "}, True, "0000-0002-3860-1376"),
        (
            {"test": f" {const.URL_ORCID}/0000-0002-3860-1376 "},
            True,
            "0000-0002-3860-1376",
        ),
    ],
)
def test_orcid_field(data, is_valid, result):
    """Test if the custom "OrcidField" works correctly."""

    class _TestForm(BaseForm):
        test = OrcidField("Test")

    form = _TestForm(formdata=MultiDict(data))

    assert form.validate() is is_valid

    if is_valid:
        assert form.test.data == result
    else:
        assert form.test.data == data["test"]
        assert "Not a valid ORCID iD." in form.errors["test"]


@pytest.mark.parametrize(
    "data,is_valid,result",
    [
        (None, True, const.USER_CONFIG_HOME_LAYOUT_DEFAULT),
        (
            {"test": json.dumps(const.USER_CONFIG_HOME_LAYOUT_DEFAULT)},
            True,
            const.USER_CONFIG_HOME_LAYOUT_DEFAULT,
        ),
        ({"test": "[]"}, True, []),
        ({"test": "[{}]"}, False, const.USER_CONFIG_HOME_LAYOUT_DEFAULT),
    ],
)
def test_home_layout_field(data, is_valid, result):
    """Test if the custom "HomeLayoutField" works correctly."""

    class _TestForm(BaseForm):
        test = HomeLayoutField("Test")

    form = _TestForm(formdata=MultiDict(data))

    assert form.validate() is is_valid
    assert form.test.data == result

    if not is_valid:
        assert "Invalid data structure." in form.errors["test"]


@pytest.mark.parametrize(
    "data,is_valid,result",
    [
        (None, True, None),
        ({"test": ""}, True, None),
        ({"test": "foo.bar"}, False, None),
        (
            {"test": " record.read collection.read record.read "},
            True,
            "collection.read record.read",
        ),
    ],
)
def test_scopes_field(data, is_valid, result):
    """Test if the custom "ScopesField" works correctly."""

    class _TestForm(BaseForm):
        test = ScopesField("Test")

    form = _TestForm(formdata=MultiDict(data))

    assert form.validate() is is_valid

    if is_valid:
        assert form.test.data == result
    else:
        assert form.test.data == data["test"]
        assert "One or more scopes are invalid." in form.errors["test"]


@pytest.mark.parametrize(
    "data,is_valid,result",
    [
        (None, True, []),
        ({"test": ""}, True, []),
        ({"test": " HTTP://Localhost"}, True, ["http://localhost"]),
        (
            {"test": " HTTP://Localhost \r\n HTTPS://Example.Com "},
            True,
            ["http://localhost", "https://example.com"],
        ),
        ({"test": "file://test.txt"}, True, ["file://test.txt"]),
        ({"test": "test"}, False, None),
        ({"test": "http:test"}, False, None),
        ({"test": "http://"}, False, None),
        ({"test": "http://example.com#test"}, False, None),
        ({"test": f"https://{'x' * 2049}"}, False, None),
    ],
)
def test_redirect_uris_field(data, is_valid, result):
    """Test if the custom "RedirectURIsField" works correctly."""

    class _TestForm(BaseForm):
        test = RedirectURIsField("Test")

    form = _TestForm(formdata=MultiDict(data))

    assert form.validate() is is_valid

    if is_valid:
        assert form.test.data == result
    else:
        assert form.test.data == data["test"]
        assert "One or more redirect URIs are invalid." in form.errors["test"]
