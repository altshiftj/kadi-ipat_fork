# pylint: skip-file

from flask_pluginengine import PluginEngine

from kadi.lib.plugins.core import KadiPlugin


class KadiPluginEngine(PluginEngine):
    plugin_class = KadiPlugin


plugin_engine = KadiPluginEngine()
