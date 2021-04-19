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

from kadi.modules.records.previews import get_preview_data


def test_get_preview_data(monkeypatch, tmp_path, new_file):
    """Test if determining the fallback preview data of files works correctly."""
    monkeypatch.setitem(current_app.config, "STORAGE_PATH", tmp_path)

    text_data = 10 * b"x"
    text_file = new_file(file_data=text_data)
    empty_file = new_file(file_data=b"")

    assert get_preview_data(text_file) == (
        "text;ascii",
        text_data.decode(encoding="ascii"),
    )
    assert get_preview_data(empty_file) is None
