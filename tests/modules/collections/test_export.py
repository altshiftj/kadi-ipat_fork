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
from flask import json

from kadi.lib.resources.utils import add_link
from kadi.modules.collections.export import get_export_data


@pytest.mark.parametrize("exclude_records", [True, False])
def test_get_export_data_json(
    exclude_records, dummy_collection, dummy_record, dummy_user
):
    """Test if the collection JSON export works correctly."""
    add_link(dummy_collection.records, dummy_record, user=dummy_user)

    export_filter = {"user": True, "records": exclude_records}
    json_data = get_export_data(
        dummy_collection, "json", export_filter=export_filter, user=dummy_user
    )

    assert json_data is not None

    collection_data = json.loads(json_data.read().decode())

    assert "creator" not in collection_data

    if exclude_records:
        assert "records" not in collection_data
    else:
        assert "records" in collection_data
        assert len(collection_data["records"]) == 1

        record_data = collection_data["records"][0]

        assert "creator" not in record_data
        assert "files" in record_data
        assert record_data["links"] == []


def test_get_export_data_qr(dummy_collection, dummy_user):
    """Test if the collection QR code export works correctly."""
    assert get_export_data(dummy_collection, "qr", user=dummy_user).getvalue()
