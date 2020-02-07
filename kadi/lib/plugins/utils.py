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
