from .args import ArgumentParser
from .core import CalculationTool
from kadi.ext.plugin_engine import plugin_engine


def _get_plugin_types(base):
    plugins = plugin_engine.get_active_plugins().values()
    return [plugin for plugin in plugins if isinstance(plugin, base)]


def get_calculation_tools(names_only=False):
    tools = _get_plugin_types(CalculationTool)
    if names_only:
        return [tool.name for tool in tools]
    return tools


def parse_calculation_args(tool, input_dict):
    tool = plugin_engine.get_plugin(tool)

    if tool in get_calculation_tools():
        parser = ArgumentParser()
        for arg in tool.args:
            parser.add_arg(arg)

        return parser.parse_args(input_dict)
    return None
