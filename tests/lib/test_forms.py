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
from datetime import timezone

import pytest
from werkzeug.datastructures import MultiDict
from wtforms.validators import StopValidation

from kadi.lib.forms import check_duplicate_identifier
from kadi.lib.forms import DynamicMultiSelectField
from kadi.lib.forms import DynamicSelectField
from kadi.lib.forms import JSONField
from kadi.lib.forms import KadiForm
from kadi.lib.forms import LFTextAreaField
from kadi.lib.forms import StringField
from kadi.lib.forms import TagsField
from kadi.lib.forms import UTCDateTimeField
from kadi.lib.utils import named_tuple
from kadi.modules.records.models import Record


@pytest.mark.parametrize("suffix", [None, "test"])
def test_kadi_form(suffix):
    """Test if the custom form base class works correctly."""

    class _TestForm(KadiForm):
        test = StringField()

    form = _TestForm(_suffix=suffix)

    assert (
        form.test.id
        == form.test.label.field_id
        == ("test" if suffix is None else f"test_{suffix}")
    )


@pytest.mark.parametrize(
    "data,is_valid,result",
    [(None, True, None), ({"test": "1"}, True, 1), ({"test": "test"}, False, None)],
)
def test_dynamic_select_field(data, is_valid, result):
    """Test if the custom "DynamicSelectField" works correctly."""

    class _TestForm(KadiForm):
        test = DynamicSelectField("Test", coerce=int)

    form = _TestForm(formdata=MultiDict(data))

    assert form.validate() is is_valid
    assert form.test.data == result


@pytest.mark.parametrize(
    "data,is_valid,result",
    [
        (None, True, []),
        ({"test": ["1", "2"]}, True, [1, 2]),
        ({"test": ["1", "test"]}, False, []),
    ],
)
def test_dynamic_multi_select_field(data, is_valid, result):
    """Test if the custom "DynamicMultiSelectField" works correctly."""

    class _TestForm(KadiForm):
        test = DynamicMultiSelectField("Test", coerce=int)

    form = _TestForm(formdata=MultiDict(data))

    assert form.validate() is is_valid
    assert form.test.data == result


@pytest.mark.parametrize(
    "data,is_valid,result",
    [
        (None, True, []),
        ({"test": [" A ", "a", "a   b"]}, True, ["a", "a b"]),
        ({"test": ["abcd"]}, False, "Tags cannot be longer than 3 characters."),
        ({"test": [" "]}, False, "Tags must not be empty."),
    ],
)
def test_tags_field(data, is_valid, result):
    """Test if the custom "TagsField" works correctly."""

    class _TestForm(KadiForm):
        test = TagsField("Test", max_len=3)

    form = _TestForm(formdata=MultiDict(data))

    assert form.validate() is is_valid

    if is_valid:
        assert form.test.data == result
    else:
        assert form.test.data == []
        assert result in form.errors["test"]


@pytest.mark.parametrize(
    "data,result",
    [
        (None, None),
        ({"test": "a\nb"}, "a\nb"),
        ({"test": "a\r\nb"}, "a\nb"),
    ],
)
def test_lf_text_area_field(data, result):
    """Test if the custom "LFTextAreaField" works correctly."""

    class _TestForm(KadiForm):
        test = LFTextAreaField("Test")

    form = _TestForm(formdata=MultiDict(data))

    assert form.validate()
    assert form.test.data == result


@pytest.mark.parametrize(
    "data,is_valid",
    [
        (None, True),
        ({"test": "test"}, False),
        ({"test": "2020-01-01T00:00:00.000Z"}, True),
    ],
)
def test_utc_date_time_field(data, is_valid):
    """Test if the custom "UTCDateTimeField" works correctly."""

    class _TestForm(KadiForm):
        test = UTCDateTimeField("Test")

    form = _TestForm(formdata=MultiDict(data))

    assert form.validate() is is_valid

    if form.test.data is not None:
        assert form.test.data.tzinfo == timezone.utc


@pytest.mark.parametrize(
    "data,is_valid,result",
    [
        (None, True, None),
        ({"test": "[]"}, True, []),
        ({"test": "["}, False, "Invalid JSON data."),
    ],
)
def test_json_field(data, is_valid, result):
    """Test if the custom "JSONField" works correctly."""

    class _TestForm(KadiForm):
        test = JSONField("Test")

    form = _TestForm(formdata=MultiDict(data))

    assert form.validate() is is_valid

    if is_valid:
        assert form.test.data == result
    else:
        assert form.test.data is None
        assert result in form.errors["test"]


def test_check_duplicate_identifier(dummy_record):
    """Test if checking for a duplicate identifier works correctly."""
    check_duplicate_identifier(named_tuple("Field", data="test"), Record)
    check_duplicate_identifier(
        named_tuple("Field", data=dummy_record.identifier), Record, exclude=dummy_record
    )

    with pytest.raises(StopValidation):
        check_duplicate_identifier(
            named_tuple("Field", data=dummy_record.identifier), Record
        )
