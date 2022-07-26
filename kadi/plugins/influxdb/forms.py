# Copyright 2022 Karlsruhe Institute of Technology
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
from flask_babel import gettext as _
from marshmallow import fields
from marshmallow import ValidationError

from .core import PLUGIN_NAME
from kadi.lib.schemas import KadiSchema
from kadi.plugins import JSONField
from kadi.plugins import PluginConfigForm


class _InfluxDBSchema(KadiSchema):
    name = fields.String(required=True)
    token = fields.String(required=True)
    title = fields.String(required=True)


class InfluxDBField(JSONField):
    """Custom field to process and validate preferences for the influxdb database
    configurations."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    def process_formdata(self, valuelist):
        super().process_formdata(valuelist)

        if valuelist:
            try:
                schema = _InfluxDBSchema(many=True)
                self.data = schema.load(self.data)

            except ValidationError as e:
                self.data = self.default
                raise ValueError(_("Invalid data structure.")) from e


class InfluxDBPluginConfigForm(PluginConfigForm):
    """Form for the whole plugin."""

    influxdbs = InfluxDBField()
    influxdbs_config_key = f"{PLUGIN_NAME.upper()}_INFLUXDBS"

    def __init__(self, *args, **kwargs):
        super().__init__(
            *args, plugin_name=PLUGIN_NAME, encrypted_fields={"influxdbs"}, **kwargs
        )
