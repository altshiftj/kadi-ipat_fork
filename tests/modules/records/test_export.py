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
from flask import json

from kadi.modules.records.export import get_export_data
from kadi.modules.records.links import create_record_link


def test_get_export_data_json(dummy_collection, dummy_record, dummy_user, new_record):
    """Test if the record JSON export works correctly."""
    extra_1 = {
        "key": "test",
        "type": "dict",
        "value": [{"key": "test", "type": "str", "value": None}],
    }
    filtered_extra_1 = {"key": "test", "type": "dict", "value": []}
    extra_2 = {"key": "test2", "type": "str", "value": None}

    dummy_record.extras = [extra_1]
    record = new_record(extras=[extra_2, extra_1])

    create_record_link("out", dummy_record, record, creator=dummy_user)
    create_record_link("in", record, dummy_record, creator=dummy_user)

    export_filter = {
        "user": True,
        "links": "in",
        "extras": {"test": {"test": {}}},
        "propagate_extras": True,
    }
    json_data = get_export_data(
        dummy_record, "json", export_filter=export_filter, user=dummy_user
    )

    assert json_data is not None

    record_data = json.loads(json_data.read().decode())

    assert "creator" not in record_data
    assert "files" in record_data
    assert "links" in record_data
    assert len(record_data["links"]) == 1
    assert record_data["extras"] == [filtered_extra_1]

    link_data = record_data["links"][0]

    assert "creator" not in link_data

    linked_record_data = link_data["record_to"]

    assert "creator" not in linked_record_data
    assert "files" not in linked_record_data
    assert "links" not in linked_record_data
    assert linked_record_data["extras"] == [extra_2, filtered_extra_1]


def test_get_export_data_pdf(dummy_file, dummy_record, dummy_user, new_record):
    """Test if the record PDF export works correctly."""
    record = new_record()
    create_record_link("test", dummy_record, record, creator=dummy_user)

    # Check handling of unicode characters and some extra metadata with a date.
    dummy_record.description = b"\xf0\x9f\x90\xb1".decode()
    dummy_record.extras = [
        {
            "key": "test",
            "type": "dict",
            "value": [
                {
                    "key": "test",
                    "type": "date",
                    "value": "2020-01-01T12:34:56.789000+00:00",
                }
            ],
        }
    ]

    assert get_export_data(dummy_record, "pdf", user=dummy_user).getvalue()


def test_get_export_data_qr(dummy_record, dummy_user):
    """Test if the record QR code export works correctly."""
    assert get_export_data(dummy_record, "qr", user=dummy_user).getvalue()
