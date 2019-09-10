from .args import ArgumentParser
from .core import CalculationTool
from kadi.ext.plugin_engine import plugin_engine

def _get_plugin_types(base):
    plugins = plugin_engine.get_active_plugins().values()
    return [plugin for plugin in plugins if isinstance(plugin, base)]

def get_calculation_tools():
    return _get_plugin_types(CalculationTool)

def parse_calculation_args(tool, input_dict):
    tool = plugin_engine.get_plugin(tool)

    if tool in get_calculation_tools():
        parser = ArgumentParser()
        for arg in tool.args:
            parser.add_arg(arg)

        return parser.parse_args(input_dict)
    return None
