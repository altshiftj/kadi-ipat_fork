# Copyright 2024 Karlsruhe Institute of Technology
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

from kadi.modules.templates.utils import search_templates


def test_search_templates_passes_identifier_contains(
    monkeypatch, dummy_template, dummy_user
):
    """Test identifier-only query is passed through to search_resources."""
    captured = {}

    def fake_search_resources(model, **kwargs):
        captured.update(kwargs)
        return [], 0

    monkeypatch.setattr(
        "kadi.modules.templates.utils.search_resources", fake_search_resources
    )

    search_templates(identifier_contains="dummy", user=dummy_user)

    assert captured["identifier_contains"] == "dummy"
