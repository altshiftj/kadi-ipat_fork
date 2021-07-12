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
from kadi.lib.conversion import parse_boolean_string
from kadi.lib.conversion import parse_datetime_string
from kadi.lib.conversion import strip_markdown


def test_parse_datetime_string():
    """Test if datetime strings are parsed correctly."""
    date_time = parse_datetime_string("2020-01-01T12:34:56.000Z")

    assert parse_datetime_string("test") is None
    assert parse_datetime_string("2020-01-01T12:34:56Z") == date_time
    assert parse_datetime_string("2020-01-01T12:34:56+00:00") == date_time
    assert parse_datetime_string("2020-01-01T12:34:56.00000Z") == date_time
    assert parse_datetime_string("2020-01-01T12:34:56.00000+00:00") == date_time


def test_parse_boolean_string():
    """Test if boolean strings are parsed correctly."""
    assert parse_boolean_string("TRUE")
    assert parse_boolean_string("t")
    assert parse_boolean_string("Yes")
    assert parse_boolean_string("Y")
    assert parse_boolean_string("1")
    assert not parse_boolean_string("FALSE")
    assert not parse_boolean_string("test")
    assert not parse_boolean_string("No")
    assert not parse_boolean_string("N")
    assert not parse_boolean_string("0")
    assert not parse_boolean_string(0)
    assert not parse_boolean_string(False)


def test_strip_markdown():
    """Test if markdown is stripped correctly from strings."""
    assert strip_markdown("# a") == "a"
    assert strip_markdown("*<b>a</b>*") == "<b>a</b>"
