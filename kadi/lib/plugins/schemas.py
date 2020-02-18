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


# pylint: skip-file


from marshmallow import fields

from kadi.lib.format import pretty_type_name
from kadi.lib.schemas import KadiSchema


class ArgumentSchema(KadiSchema):
    name = fields.Str(dump_only=True)

    title = fields.Str(dump_only=True)

    description = fields.Str(dump_only=True)

    required = fields.Boolean(dump_only=True)

    one_of = fields.Raw(dump_only=True)

    default = fields.Raw(dump_only=True)

    nargs = fields.Integer(dump_only=True)

    arg_type = fields.Method('_generate_arg_type')

    def _generate_arg_type(self, obj):
        return pretty_type_name(obj.arg_type)


class CalculationToolSchema(KadiSchema):
    name = fields.Str(dump_only=True)

    title = fields.Str(dump_only=True)

    description = fields.Str(dump_only=True)

    version = fields.Str(dump_only=True)

    args = fields.Nested(ArgumentSchema, many=True, dump_only=True)

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
