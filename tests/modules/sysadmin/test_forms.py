# Copyright 2021 Karlsruhe Institute of Technology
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
from werkzeug.datastructures import MultiDict

from kadi.lib.config.core import get_sys_config
from kadi.lib.config.models import ConfigItem
from kadi.lib.forms import KadiForm
from kadi.lib.forms import StringField
from kadi.modules.sysadmin.forms import BaseConfigForm
from kadi.modules.sysadmin.forms import NavFooterField


@pytest.mark.parametrize(
    "data,is_valid,result",
    [
        (None, True, []),
        ({"test": '[["foo", "bar"]]'}, True, [["foo", "bar"]]),
        ({"test": '["foo", "bar"}'}, False, "Invalid JSON data."),
        ({"test": '["foo", "bar"]'}, False, "Invalid data structure."),
        ({"test": '{"foo": "bar"}'}, False, "Invalid data structure."),
    ],
)
def test_nav_footer_field(data, is_valid, result):
    """Test if the custom "NavFooterField" works correctly."""

    class _TestForm(KadiForm):
        test = NavFooterField("Test")

    form = _TestForm(formdata=MultiDict(data))

    assert form.validate() is is_valid

    if is_valid:
        assert form.test.data == result
    else:
        assert form.test.data == []
        assert result in form.errors["test"]


def test_base_config_form():
    """Test if the config form base class works correctly."""
    ConfigItem.create(key="FOO", value="bar")
    ConfigItem.create(key="TESTING", value="true")

    class _TestForm(BaseConfigForm):
        # Does not exist in the config.
        foo = StringField()  # pylint: disable=disallowed-name

        # Actually exists in the config.
        testing = StringField()

    # Test prefilling of the form data.
    form = _TestForm()

    assert form.foo.data == "bar"
    assert form.testing.data == "true"

    # Test prefilling of the form data when ignoring one value.
    form = _TestForm(ignored_fields={"foo"})

    assert form.foo.data is None
    assert form.testing.data == "true"

    # Test actually populating the config based on the form data, which should only work
    # for the config key that actually exists ("TESTING").
    form = _TestForm(formdata=MultiDict({"foo": "baz", "testing": "false"}))
    form.set_config_values()

    assert get_sys_config("FOO", use_fallback=False) == "bar"
    assert get_sys_config("TESTING", use_fallback=False) == "false"
