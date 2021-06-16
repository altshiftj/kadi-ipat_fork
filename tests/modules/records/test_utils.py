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
import os

import magic
import pytest

from kadi.modules.records.models import RecordLink
from kadi.modules.records.utils import get_export_data
from kadi.modules.records.utils import get_record_links_graph
from kadi.modules.records.utils import RecordPDF


def test_record_pdf(tmp_path, dummy_file, dummy_record, dummy_user):
    """Test if record PDFs are generated correctly."""
    pdf_path = os.path.join(tmp_path, "test.pdf")

    # Check handling of unicode characters and some extra metadata with a date.
    dummy_record.description = b"\xf0\x9f\x90\xb1".decode()
    dummy_record.extras = [
        {
            "key": "sample",
            "type": "dict",
            "value": [
                {
                    "key": "sample",
                    "type": "date",
                    "value": "2020-01-01T12:34:56.789000+00:00",
                }
            ],
        }
    ]
    RecordPDF(dummy_record, user=dummy_user).output(pdf_path)

    assert os.path.isfile(pdf_path)
    assert magic.from_file(pdf_path, mime=True) == "application/pdf"


@pytest.mark.parametrize("export_type", ["dict", "json", "pdf", "qr"])
def test_get_export_data(export_type, dummy_record, dummy_user):
    """Test if records are exported correctly."""
    assert get_export_data(dummy_record, export_type=export_type, user=dummy_user)


def test_get_record_links_graph(dummy_record, dummy_user, new_record):
    """Test if record link graph data is generated correctly."""
    record = new_record()
    link = RecordLink.create(name="test", record_from=dummy_record, record_to=record)

    data = get_record_links_graph(dummy_record, user=dummy_user)

    assert len(data["nodes"]) == 2
    assert data["links"] == [
        {
            "source": dummy_record.id,
            "target": record.id,
            "name": link.name,
            "name_full": link.name,
            "link_index": 1,
            "link_length": len(link.name),
        }
    ]
