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
from kadi.modules.templates.forms import NewExtrasTemplateForm
from kadi.modules.templates.forms import NewRecordTemplateForm
from kadi.modules.templates.models import TemplateType


def test_new_record_template_form_template(dummy_license, dummy_record, new_template):
    """Test if prefilling a "NewRecordTemplateForm" with a template works correctly."""
    template = new_template(
        data={
            "identifier": "test",
            "type": "test",
            "license": dummy_license.name,
            "tags": ["test"],
            "extras": [{"type": "str", "key": "test", "value": "test"}],
        }
    )
    form = NewRecordTemplateForm(template=template)

    template_type = template.data["type"]
    tag = template.data["tags"][0]

    assert form.identifier.data == template.identifier
    assert form.record_identifier.data == template.data["identifier"]
    assert form.record_type.initial == (template_type, template_type)
    assert form.record_license.initial == (dummy_license.name, dummy_license.title)
    assert form.record_tags.initial == [(tag, tag)]
    assert form.record_extras.data == template.data["extras"]


def test_new_record_template_form_record(dummy_license, dummy_record, new_record):
    """Test if prefilling a "NewRecordTemplateForm" with a record works correctly."""
    record = new_record(
        type="test",
        license=dummy_license.name,
        tags=["test"],
        extras=[{"type": "str", "key": "test", "value": "test"}],
    )
    form = NewRecordTemplateForm(record=record)

    tag = record.tags.first().name

    assert form.record_identifier.data == record.identifier
    assert form.record_type.initial == (record.type, record.type)
    assert form.record_license.initial == (dummy_license.name, dummy_license.title)
    assert form.record_tags.initial == [(tag, tag)]
    assert form.record_extras.data == [{"type": "str", "key": "test", "value": None}]


def test_new_extras_template_form_template(new_template):
    """Test if prefilling a "NewExtrasTemplateForm" with a template works correctly."""
    template = new_template(
        type=TemplateType.EXTRAS, data=[{"type": "str", "key": "test", "value": "test"}]
    )
    form = NewExtrasTemplateForm(template=template)

    assert form.identifier.data == template.identifier
    assert form.extras.data == template.data


def test_new_extras_template_form_record(dummy_record):
    """Test if prefilling a "NewExtrasTemplateForm" with a record works correctly."""
    dummy_record.extras = [{"type": "str", "key": "test", "value": "test"}]
    form = NewExtrasTemplateForm(record=dummy_record)

    assert form.extras.data == [{"type": "str", "key": "test", "value": None}]
