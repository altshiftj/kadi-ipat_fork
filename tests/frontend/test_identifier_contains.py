# Copyright 2025 Karlsruhe Institute of Technology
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

from pathlib import Path


FILTER_TEMPLATES = [
    "kadi/modules/records/templates/records/records.html",
    "kadi/modules/collections/templates/collections/collections.html",
    "kadi/modules/groups/templates/groups/groups.html",
    "kadi/modules/templates/templates/templates/templates.html",
]


def test_identifier_contains_is_in_filters_not_search_form():
    search_form = Path(
        "kadi/assets/scripts/components/global/search/SearchForm.vue"
    ).read_text(encoding="utf-8")

    assert "identifier_contains" not in search_form

    for template in FILTER_TEMPLATES:
        content = Path(template).read_text(encoding="utf-8")
        assert "identifier_contains" in content
