from contextlib import contextmanager

from flask_pluginengine import Plugin
from marshmallow import ValidationError

from kadi.lib.storage.files import open_file as _open_file
from kadi.lib.extras import ExtraSchema

class KadiPlugin(Plugin):
    """Kadi plugin base class.

    Plugins should not inherit this class directly, but rather one of the
    specific base classes.
    """

class CalculationTool(KadiPlugin):
    """Base class for calculation tools.

    Provides some helper methods to make interacting with resources easier for
    tools without needing to know too much about the internals.
    """

    args = []

    @classmethod
    @contextmanager
    def open_file(cls, file, mode='rb'):
        with _open_file(
                    str(file.id),
                    mode=mode,
                    storage_type=file.storage_type,
                ) as file:
            yield file

    @classmethod
    def add_extra(cls, record, **kwargs):
        try:
            extra = ExtraSchema().load(kwargs)
        except ValidationError:
            return False

        record.add_extra(extra)
        return True

    def calculate(self, record, args, task=None):
        pass
