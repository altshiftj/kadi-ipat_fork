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


from kadi.ext.plugin_engine import plugin_engine

from .args import ArgumentParser
from .core import CalculationTool


def _get_plugins(base):
    plugins = plugin_engine.get_active_plugins().values()
    return [plugin for plugin in plugins if isinstance(plugin, base)]


def get_calculation_tools():
    tools = _get_plugins(CalculationTool)
    return sorted(tools, key=lambda tool: tool.name)


def parse_calculation_args(tool, input_dict):
    tool = plugin_engine.get_plugin(tool)

    if tool in get_calculation_tools():
        parser = ArgumentParser()
        for arg in tool.args:
            parser.add_arg(arg)

        return parser.parse_args(input_dict)
    return None
